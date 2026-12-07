// No model evaluation or tool execution. Load only GGUF vocabulary / template.
#include "chat.h"
#include "llama.h"

#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>

int main(int argc, char ** argv) {
    if (argc != 3) { std::cerr << "usage: parser_probe weights.gguf request.json\n"; return 2; }
    try {
        std::ifstream req(argv[2]);
        const std::string text((std::istreambuf_iterator<char>(req)), {});
        const common_json body = common_json::parse(text);
        llama_backend_init();
        auto model_params = llama_model_default_params();
        model_params.vocab_only = true;
        model_params.n_gpu_layers = 0;
        auto * model = llama_model_load_from_file(argv[1], model_params);
        if (!model) { throw std::runtime_error("could not load GGUF vocabulary"); }
        const auto * vocab = llama_model_get_vocab(model);
        {
            auto tmpls = common_chat_templates_init(model, "");
            auto caps = common_chat_templates_get_caps(tmpls.get());
            common_chat_templates_inputs input;
            input.messages = common_chat_msgs_parse_oaicompat(body.at("messages"));
            input.tools = common_chat_tools_parse_oaicompat(body.at("tools"));
            input.tool_choice = COMMON_CHAT_TOOL_CHOICE_AUTO;
            input.parallel_tool_calls = caps.at("supports_parallel_tool_calls").get<bool>();
            input.reasoning_format = COMMON_REASONING_FORMAT_NONE;
            input.enable_thinking = false;
            const std::string json = R"({"name":"bash","arguments":{"command":"ls inbox","description":"Inspect the fixture inventory."}})";
            common_json output = common_json::object();
            for (auto kind : {false, true}) {
                auto session = common_chat_session(tmpls.get(), vocab, input);
                const auto probe = kind ? "<tool_call>\n" + json + "\n</tool_call>" : json;
                const auto & msg = session.finish(common_chat_input_tokenize(vocab, probe));
                auto answer = common_json::object();
                answer["tool_calls"] = msg.tool_calls.size();
                answer["content"] = msg.content;
                if (!msg.tool_calls.empty()) {
                    answer["tool_name"] = msg.tool_calls[0].name;
                    answer["arguments"] = msg.tool_calls[0].arguments;
                }
                output[kind ? "enveloped" : "bare"] = answer;
                output["format"] = common_chat_format_name(session.format());
                output["rendered_prompt"] = session.prompt().str();
            }
            std::cout << output.dump() << "\n";
        }
        llama_model_free(model);
        llama_backend_free();
    } catch (const std::exception & e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
