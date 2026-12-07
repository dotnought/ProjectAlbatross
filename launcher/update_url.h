// Release links accepted by the Albatross updater.
#pragma once

#include <string_view>

inline bool is_project_url(std::string_view url, std::string_view path = "") {
    constexpr std::string_view repo = "https://github.com/dotnought/ProjectAlbatross/";
    if (!url.starts_with(repo) || url.find("..") != url.npos || url.find_first_of("%\\?#") != url.npos)
        return false;
    for (unsigned char c : url)
        if (c <= 0x20 || c >= 0x7f) return false;
    url.remove_prefix(repo.size());
    return url.starts_with(path);
}
