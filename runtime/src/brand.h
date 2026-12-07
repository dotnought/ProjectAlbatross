// Public branding and desktop integration. Game-folder and save identifiers are managed separately.
#pragma once

#include <string>

#define NX_PRODUCT_NAME "Project Albatross"
#define NX_PRODUCT_TAGLINE "New Horizons. Smoother skies."
#define NX_DESKTOP_ID "io.github.dotnought.ProjectAlbatross"

inline std::string nx_game_window_title(const char* game) { return std::string(NX_PRODUCT_NAME " \xE2\x80\x94 ") + game; }
