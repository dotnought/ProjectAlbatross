// Problem reports (bug_report.h).
#include "bug_report.h"

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <thread>
#include <vector>

#if defined(_WIN32)
#include <windows.h>
#elif defined(__APPLE__)
#include <sys/sysctl.h>
#endif
#if !defined(_WIN32)
#include <sys/utsname.h>
#endif

#if !defined(__ANDROID__)
#include <SDL3/SDL_filesystem.h>
#include <SDL3/SDL_process.h>
#endif

#include <nx/runtime.h>

#include "brand.h"
#include "platform.h"

namespace nx {

namespace fs = std::filesystem;

namespace {

std::string utf8(const fs::path& p) {  // u8string is char8_t from C++20
    auto u = p.u8string();
    return std::string(u.begin(), u.end());
}

std::string home() {
#if defined(_WIN32)
    const char* h = std::getenv("USERPROFILE");
#else
    const char* h = std::getenv("HOME");
#endif
    return h ? h : "";
}

std::string read_file(const std::string& path) {
    std::ifstream f(fs::u8path(path), std::ios::binary);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

// The home folder's path appears in the logs (the data folder, the pipeline cache): replaced by "~".
std::string scrub(std::string text) {
    std::string h = home();
    if (h.size() < 2) return text;
    for (size_t at = text.find(h); at != std::string::npos; at = text.find(h, at + 1)) text.replace(at, h.size(), "~");
    return text;
}

bool copy_scrubbed(const std::string& from, const fs::path& to) {
    std::error_code ec;
    if (!fs::exists(fs::u8path(from), ec)) return false;
    std::ofstream out(to, std::ios::binary);
    out << scrub(read_file(from));
    return bool(out);
}

#if defined(__APPLE__)
std::string sysctl_string(const char* name) {
    char buf[256] = {};
    size_t n = sizeof buf - 1;
    return sysctlbyname(name, buf, &n, nullptr, 0) == 0 ? std::string(buf) : std::string("?");
}
#endif

std::string system_lines() {
    std::ostringstream s;
    s << NX_PRODUCT_NAME " " << NX_VERSION_STRING << "\n";
#if defined(__APPLE__)
    uint64_t mem = 0;
    size_t n = sizeof mem;
    sysctlbyname("hw.memsize", &mem, &n, nullptr, 0);
    s << "macOS " << sysctl_string("kern.osproductversion") << " (" << sysctl_string("kern.osversion") << ")\n";
    s << "CPU: " << sysctl_string("machdep.cpu.brand_string") << ", " << std::thread::hardware_concurrency()
      << " threads\n";
    s << "Model: " << sysctl_string("hw.model") << "\n";
    s << "RAM: " << (mem >> 20) << " MiB\n";
#elif defined(_WIN32)
    s << "Windows\nCPU threads: " << std::thread::hardware_concurrency() << "\n";
#else
    utsname u{};
    if (uname(&u) == 0) s << u.sysname << " " << u.release << " " << u.machine << "\n";
    s << "CPU threads: " << std::thread::hardware_concurrency() << "\n";
#endif
    s << "The GPU, the settings in effect and any crash are in nx.log (and nx-previous.log for the session before).\n";
    return s.str();
}

// A folder on the desktop when there is one, else next to the logs.
fs::path destination() {
    std::error_code ec;
#if !defined(__ANDROID__)  // where the system says it is: in another language, moved, or in OneDrive
    if (const char* d = SDL_GetUserFolder(SDL_FOLDER_DESKTOP); d && *d && fs::is_directory(fs::u8path(d), ec)) return fs::u8path(d);
#endif
    fs::path desk = fs::u8path(home()) / "Desktop";
    if (!home().empty() && fs::is_directory(desk, ec)) return desk;
    return fs::u8path(log_file_path()).parent_path();
}

bool zip_folder(const fs::path& dir, const fs::path& zip) {
#if defined(__ANDROID__)
    return false;  // keep the uncompressed report
#else
    std::error_code ec;
    const fs::path input = fs::absolute(dir, ec);
    if (ec) return false;
    const fs::path output = fs::absolute(zip, ec);
    if (ec) return false;
#if defined(__APPLE__)
    const std::vector<std::string> args = {"/usr/bin/ditto", "-c", "-k", "--norsrc", "--keepParent",
                                           utf8(input), utf8(output)};
#elif defined(_WIN32)
    wchar_t system[MAX_PATH];
    const UINT size = GetSystemDirectoryW(system, MAX_PATH);
    if (!size || size >= MAX_PATH) return false;
    const std::vector<std::string> args = {utf8(fs::path(system) / "tar.exe"), "-a", "-cf", utf8(output),
                                           "-C", utf8(input.parent_path()), utf8(input.filename())};
#else
    std::vector<std::string> args = {"zip", "-qj", utf8(output)};
    for (const char* name : {"nx.log", "nx-previous.log", "config.ini", "system.txt"})
        if (fs::is_regular_file(input / name, ec)) args.push_back(utf8(input / name));
    if (args.size() == 3) return false;
#endif
    std::vector<const char*> argv;
    for (const auto& arg : args) argv.push_back(arg.c_str());
    argv.push_back(nullptr);
    SDL_Process* proc = SDL_CreateProcess(argv.data(), false);
    if (!proc) return false;
    int code = -1;
    const bool ok = SDL_WaitProcess(proc, true, &code) && code == 0;
    SDL_DestroyProcess(proc);
    return ok && fs::is_regular_file(output, ec);
#endif
}

}  // namespace

bool previous_session_failed() {
    std::string prev = log_file_path() + ".prev";
    std::ifstream f(fs::u8path(prev));
    std::string line;
    while (std::getline(f, line))
        if (line.rfind("CRASH:", 0) == 0 || line.rfind("FATAL:", 0) == 0 || line.rfind("hang: no frame", 0) == 0)
            return true;
    return false;
}

std::string write_bug_report(std::string& error) {
    nx::log("report: creating a problem report");  // opens the log (and keeps the last one as .prev) when not yet
    std::string log = log_file_path();
    if (log.empty()) return error = "no log file", "";
    char stamp[32];
    std::time_t t = std::time(nullptr);
    std::strftime(stamp, sizeof stamp, "%Y%m%d-%H%M%S", std::localtime(&t));
    const fs::path base = destination() / (std::string("ACNH-Recomp-report-") + stamp);
    std::error_code ec;
    fs::path dir;
    for (int attempt = 0; attempt < 100; ++attempt) {
        fs::path candidate = base;
        if (attempt) candidate += "-" + std::to_string(attempt);
        if (fs::create_directory(candidate, ec)) {
            dir = std::move(candidate);
            break;
        }
        if (ec) return error = ec.message(), "";
    }
    if (dir.empty()) return error = "could not reserve a report folder", "";
    copy_scrubbed(log, dir / "nx.log");
    copy_scrubbed(log + ".prev", dir / "nx-previous.log");
    copy_scrubbed(plat::data_root() + "/config.ini", dir / "config.ini");
    {
        std::ofstream f(dir / "system.txt");
        f << system_lines();
    }
    fs::path zip = dir;
    zip += ".zip";
    if (zip_folder(dir, zip)) {
        fs::remove_all(dir, ec);
        return utf8(zip);
    }
    return utf8(dir);
}

bool report_mode() {
    if (!std::getenv("NX_REPORT")) return false;
    std::string error, path = write_bug_report(error);
    std::printf("%s\n", path.empty() ? ("report failed: " + error).c_str() : path.c_str());
    return true;
}

}  // namespace nx
