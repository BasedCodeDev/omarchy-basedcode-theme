"""Manage the shared, palette-gated Hyprland template extension."""
import hashlib
from pathlib import Path

RELATIVE = Path('.config/omarchy/themed/hyprland.lua.tpl')
STOCK = Path('/usr/share/omarchy/default/themed/hyprland.lua.tpl')
BEGIN = '-- BEGIN BASEDCODE LOCKED GROUPS\n'
END = '-- END BASEDCODE LOCKED GROUPS\n'
BLOCK = BEGIN + '''do
  local colour = {{ hypr_gradient basedcode_locked_group disabled }}
  -- Only these palettes opt in. Use a softer 25% opacity for locked indicators.
  if type(colour) == "string" and colour:match("^#%x%x%x%x%x%x$") then
    local locked = "rgba(" .. colour:sub(2) .. "40)"
    hl.config({ group = {
      col = { border_locked_active = locked, border_locked_inactive = locked },
      groupbar = { col = { locked_active = locked, locked_inactive = locked } },
    } })
  end
end
''' + END


def extend(text):
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError('Malformed Basedcode template markers; template left unchanged')
        start = text.index(BEGIN)
        end = text.index(END) + len(END)
        if end <= start:
            raise ValueError('Reversed Basedcode template markers')
        return text[:start] + BLOCK + text[end:]
    return text + ('\n' if text and not text.endswith('\n') else '') + BLOCK


def install(home, backup):
    path = home / RELATIVE
    if path.is_symlink():
        raise ValueError('Refusing to replace a symlinked Hyprland template')
    previous = path.read_bytes() if path.exists() else None
    content = extend((previous if previous is not None else STOCK.read_bytes()).decode()).encode()
    if previous is not None:
        (backup / 'previous-hyprland.lua.tpl').write_bytes(previous)
    metadata = {'existed': previous is not None, 'installed_sha256': hashlib.sha256(content).hexdigest()}
    # Persist recovery data before changing the template.
    import json
    (backup / 'locked-groups-template.json').write_text(json.dumps(metadata) + '\n')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def restore(home, backup):
    import json
    metadata = backup / 'locked-groups-template.json'
    if not metadata.exists():
        return  # Backwards compatibility with older installer records.
    record = json.loads(metadata.read_text())
    path = home / RELATIVE
    previous = (backup / 'previous-hyprland.lua.tpl').read_bytes() if record['existed'] else None
    current = path.read_bytes() if path.exists() else None
    if current == previous:
        return
    if path.is_symlink() or current is None or hashlib.sha256(current).hexdigest() != record['installed_sha256']:
        raise ValueError('Hyprland template changed since installation; preserve your edits before rollback')
    if previous is None:
        path.unlink()
    else:
        path.write_bytes(previous)
