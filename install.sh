#!/bin/bash
# Run inside Omarchy, from the source tree or a release archive.
set -euo pipefail
cd -- "$(dirname "$0")"
theme="$HOME/.config/omarchy/themes/hoshimori"
app="$HOME/.local/share/kasane"
location="$HOME/.config/kasane/location.toml"
units="$HOME/.config/systemd/user"
source_dir=.
[[ ! -f theme/colors.toml ]] || source_dir=theme
mode=--all
interactive=auto
for arg in "$@"; do
  case "$arg" in
    --no-setup) interactive=no ;;
    --static|--all|--engine-only) mode="$arg" ;;
    *) echo "Usage: bash install.sh [--static|--engine-only|--all] [--no-setup]" >&2; exit 2 ;;
  esac
done
command -v omarchy >/dev/null
if [[ $mode == --engine-only ]]; then
  [[ -f "$theme/colors.toml" ]] || { echo 'Install Hoshimori first.' >&2; exit 1; }
elif [[ -e $theme || -L $theme ]]; then
  if [[ ! -f "$theme/.hoshimori-local" || -L $theme || -d "$theme/.git" ]]; then
    echo 'Existing theme preserved. Use --engine-only to add Kasane.' >&2
    exit 1
  fi
fi
if [[ $mode != --static ]]; then
  test -x /usr/bin/qs || { echo "Quickshell required" >&2; exit 1; }
  systemctl --user show-environment >/dev/null
  /usr/bin/python3 -B -c 'import sys; from PIL import ImageDraw; sys.exit(0 if sys.version_info >= (3,12) and hasattr(ImageDraw.ImageDraw,"circle") else "Python 3.12+ and Pillow 10.4+ required")'
  /usr/bin/python3 -B sky/kasane.py status >/dev/null
  cli="$HOME/.local/bin/kasane"
  if [[ -L $cli || ( -e $cli && ! -f "$app/.installed" ) ]] ||
     { [[ -e $cli ]] && ! cmp -s "$cli" integration/kasane; }; then
    echo "Existing command preserved: $cli" >&2
    exit 1
  fi
  if [[ ! -f "$app/.installed" ]]; then
    for entry in "$app" "$units"/kasane.{service,timer} "$units"/kasane-layer.service "$HOME"/.config/omarchy/hooks/{theme-set,post-boot}.d/50-kasane; do
      if [[ -e $entry || -L $entry ]]; then
        echo "Existing path preserved: $entry" >&2
        exit 1
      fi
    done
  fi
  if [[ $interactive == auto && -t 0 && -t 1 ]]; then
    if command -v gum >/dev/null; then
      /usr/bin/python3 -B sky/cli.py _configure
    else
      echo 'Install gum to use kasane setup. Continuing with file-based settings.'
    fi
  fi
  if [[ -f "$app/.installed" ]]; then
    systemctl --user stop kasane.timer kasane.service kasane-layer.service
  fi
fi
if [[ $mode != --engine-only ]]; then
  install -d "$theme/backgrounds"
  install -m644 "$source_dir"/{colors.toml,shell.toml,preview.png} "$theme/"
  install -m644 "$source_dir"/backgrounds/*.jpg "$theme/backgrounds/"
  touch "$theme/.hoshimori-local"
  echo 'Hoshimori installed.'
fi
if [[ $mode == --static ]]; then exit 0; fi
install -d "$app/sky"/{data,astronomy,courtyard,lake} "$units"
touch "$app/.installed"
install -m644 sky/{*.py,Layer.qml,location.toml} "$app/sky/"
install -m644 sky/courtyard/* "$app/sky/courtyard/"
install -m644 sky/lake/*.jpg "$app/sky/lake/"
install -m644 sky/data/* "$app/sky/data/"
install -m644 sky/astronomy/{*.py,LICENSE} "$app/sky/astronomy/"
ln -sfn "$theme" "$app/theme"
if [[ ! -e "$location" ]]; then
  install -Dm600 sky/location.toml "$location"
fi
install -m644 integration/kasane.{timer,service} integration/kasane-layer.service "$units/"
install -Dm755 integration/kasane "$cli"
systemctl --user daemon-reload
omarchy hook install theme-set integration/50-kasane
omarchy hook install post-boot integration/50-kasane
/usr/bin/python3 -B sky/cli.py _record
bash integration/50-kasane
echo "Kasane installed. Run kasane setup to edit settings and omarchy theme set Hoshimori to activate."
case ":$PATH:" in
  *":$HOME/.local/bin:"*) ;;
  *) echo "Use $cli or add $HOME/.local/bin to PATH." ;;
esac
