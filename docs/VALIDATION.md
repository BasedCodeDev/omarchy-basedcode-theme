# Current theme validation

The current palette passes its automated contrast and generated-configuration checks.
Detailed current results are in `qa/validation.json`, `qa/app-validation.json`, and
`qa/nvim-highlights.json`. Foot and Ghostty validate; Hyprland and Neovim Lua parse.
Aether is tested in isolation without user plugins.

The public desktop preview is a real 2560×1440 capture of Neovim, btop, a terminal
listing and GNOME Files on a dedicated workspace. Both variants use the same
geometry and public sample files. btop's process list is hidden and networking
is restricted to loopback. The bar is temporarily shown for capture; the original
bar visibility, theme, wallpaper and workspaces are restored afterward.

GNOME Files uses native dark application styling and Yaru-purple icons. It is not
claimed to use the custom terminal background. Previews demonstrate the installed
applications, while other supported applications have generated-configuration coverage.

Wallpaper validation is in `qa/motion-validation.json`. The dark theme defaults to
an exact solid #1F241F PNG; its earlier animation is optional. The light theme uses
the softened purple animation and a matching still. No new performance benchmark
is claimed. Historical captures and benchmark results are excluded from current claims.

No real password authentication, suspend/resume, or privileged polkit action was
tested. User configuration, layouts, monitor scaling and fonts are preserved.

## White locked groups (2026-12-26)

Validated on Omarchy 4.6.3-1. `scripts/check_locked_groups.py` exercises the
real native template generator and generated Lua for this palette and stock
Catppuccin, plus repeated installation, custom template preservation, rollback,
and refusal to overwrite edits made after installation. `scripts/validate.py`,
`scripts/check_apps.py` and `scripts/check_rollback.py` pass.

All four live locked-group colour options report `66ffffff` after applying
Basedcode, with no Hyprland configuration errors. Text settings remain unchanged.
The theme token changes only locked bars and borders; the template retains alpha
`66` (40%). The user template is shared by both theme installers.
