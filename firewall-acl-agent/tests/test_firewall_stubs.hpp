#pragma once
// test_firewall_stubs.hpp — helpers compartidos entre tests del firewall
#include <string>
#include <vector>

// [SAFEEXEC-002-D347] el executor recibe el argv (sin shell). El stub guarda cada orden tal cual
// (argvs) y, además, unida con espacios (cmds), para buscar fragmentos como antes.
struct StubExecutor {
    std::vector<std::string> cmds;
    std::vector<std::vector<std::string>> argvs;
    int ret{0};
    int operator()(const std::vector<std::string>& argv) {
        argvs.push_back(argv);
        std::string cmd;
        for (const auto& a : argv) {
            if (!cmd.empty()) cmd += ' ';
            cmd += a;
        }
        cmds.push_back(cmd);
        return ret;
    }
};
