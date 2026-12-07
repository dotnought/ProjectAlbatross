// The release links the launcher accepts (launcher/update_url.h).
#include <cstdio>
#include <initializer_list>

#include "update_url.h"

static int g_failed = 0;

static void expect(bool want, const char* url, const char* path = "") {
    if (is_project_url(url, path) == want) return;
    std::fprintf(stderr, "FAIL: %s (%s) should be %s\n", url, path, want ? "accepted" : "refused");
    g_failed++;
}

int main() {
    const char* dl = "releases/download/";
    expect(true, "https://github.com/dotnought/ProjectAlbatross/releases/tag/v1.0.0");
    expect(true, "https://github.com/dotnought/ProjectAlbatross/releases/download/v1.0.0/ProjectAlbatross-v1.0.0-windows-x64.zip", dl);
    expect(false, "https://github.com/dotnought/ProjectAlbatross/releases/tag/v1.0.0", dl);
    for (const char* url : {"", "https://github.com/Nycolazs/ProjectDodo/releases/latest",
                            "https://github.com/Nycolazs/ACNHRecomp/releases/latest",
                            "https://github.com/other/ProjectAlbatross/releases/latest",
                            "https://github.com/dotnought/ProjectAlbatross.evil/releases/latest",
                            "https://github.com.evil/dotnought/ProjectAlbatross/releases/latest",
                            "http://github.com/dotnought/ProjectAlbatross/releases/latest",
                            "https://github.com/dotnought/ProjectAlbatross/releases/../other",
                            "https://github.com/dotnought/ProjectAlbatross/releases/%2e%2e/other",
                            "https://github.com/dotnought/ProjectAlbatross/releases/other?redirect=yes"})
        expect(false, url);
    if (!g_failed) std::puts("update_url: ok");
    return g_failed ? 1 : 0;
}
