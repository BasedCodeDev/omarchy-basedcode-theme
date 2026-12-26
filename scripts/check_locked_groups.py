#!/usr/bin/env python3
"""Check template lifecycle and real native rendering without touching the desktop."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from locked_groups import BLOCK, RELATIVE, install, restore

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='locked-groups-') as tmp:
    home = Path(tmp)
    template = home / RELATIVE
    backup = home/'first'; backup.mkdir()
    install(home, backup)
    first = template.read_bytes()
    second = home/'second'; second.mkdir()
    install(home, second)
    assert template.read_bytes() == first
    restore(home, second)
    assert template.read_bytes() == first
    restore(home, backup)
    assert not template.exists()
    custom = b'-- user template\nhl.config({general={gaps_in=7}})\n'
    template.write_bytes(custom)
    third = home/'third'; third.mkdir()
    install(home, third)
    assert template.read_bytes().startswith(custom)
    template.write_text(template.read_text()+'-- later edit\n')
    try:
        restore(home, third)
    except ValueError:
        pass
    else:
        raise AssertionError('Rollback overwrote subsequent edits')
    template.write_bytes(custom+BLOCK.encode())
    restore(home, third)
    assert template.read_bytes() == custom
    template.unlink()
    fourth=home/'fourth'; fourth.mkdir(); install(home,fourth)
    for palette, opted_in in ((ROOT/'theme/colors.toml',True), (Path('/usr/share/omarchy/themes/catppuccin/colors.toml'),False)):
        stage=home/'.local/state/omarchy/current/next-theme'
        if stage.exists(): shutil.rmtree(stage)
        stage.mkdir(parents=True)
        shutil.copy2(palette,stage/'colors.toml')
        env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),XDG_STATE_HOME=str(home/'.local/state'),OMARCHY_PATH='/usr/share/omarchy')
        subprocess.run(['/usr/share/omarchy/bin/omarchy-theme-set-templates'],env=env,check=True)
        output=stage/'hyprland.lua'
        assert '{{' not in output.read_text()
        # Execute actual generated Lua and record only the extension's effects.
        probe=home/'probe.lua'
        probe.write_text('''local calls = {}
hl = {config = function(config) table.insert(calls, config) end}
dofile(arg[1])
assert(#calls == tonumber(arg[2]))
local normal = calls[1]
assert(normal.group.col.border_locked_active == nil)
if #calls == 2 then
 local g = calls[2].group
 assert(g.col.border_locked_active == "rgba(FFFFFF66)")
 assert(g.col.border_locked_inactive == "rgba(FFFFFF66)")
 assert(g.groupbar.col.locked_active == "rgba(FFFFFF66)")
 assert(g.groupbar.col.locked_inactive == "rgba(FFFFFF66)")
 local count = 0
 for _ in pairs(g.groupbar) do count = count + 1 end
 assert(count == 1)
end
''')
        subprocess.run(['lua',str(probe),str(output),'2' if opted_in else '1'],check=True)
print('Locked-group rendering, stock-theme isolation, repeat install and rollback passed')
