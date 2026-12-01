# Shared environment for Bash and Zsh. Keep startup free of subprocesses here.
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
export EDITOR=vim
export VISUAL=vim

export CLICOLOR=1
export LS_COLORS='no=00:fi=00:di=00;34:ln=01;36:pi=40;33:so=01;35:do=01;35:bd=40;33;01:cd=40;33;01:or=40;31;01:ex=01;32:*.tar=01;31:*.tgz=01;31:*.arj=01;31:*.taz=01;31:*.lzh=01;31:*.zip=01;31:*.z=01;31:*.Z=01;31:*.gz=01;31:*.bz2=01;31:*.deb=01;31:*.rpm=01;31:*.jar=01;31:*.jpg=01;35:*.jpeg=01;35:*.gif=01;35:*.bmp=01;35:*.pbm=01;35:*.pgm=01;35:*.ppm=01;35:*.tga=01;35:*.xbm=01;35:*.xpm=01;35:*.tif=01;35:*.tiff=01;35:*.png=01;35:*.mov=01;35:*.mpg=01;35:*.mpeg=01;35:*.avi=01;35:*.fli=01;35:*.gl=01;35:*.dl=01;35:*.xcf=01;35:*.xwd=01;35:*.ogg=01;35:*.mp3=01;35:*.wav=01;35:*.xml=00;31:'

_dotfiles_prepend_path() {
    [ -d "$1" ] || return 0

    case ":$PATH:" in
        *":$1:"*) ;;
        *) PATH="$1${PATH:+:$PATH}" ;;
    esac
}

_dotfiles_prepend_path /usr/local/linkedin/bin
_dotfiles_prepend_path "$HOME/bin"

export VOLTA_HOME="${VOLTA_HOME:-$HOME/.volta}"
_dotfiles_prepend_path "$VOLTA_HOME/bin"

# Find Homebrew in shells that did not inherit a login PATH.
for _dotfiles_brew in /opt/homebrew /usr/local /home/linuxbrew/.linuxbrew "$HOME/.linuxbrew"; do
    if [ -x "$_dotfiles_brew/bin/brew" ]; then
        _dotfiles_prepend_path "$_dotfiles_brew/sbin"
        _dotfiles_prepend_path "$_dotfiles_brew/bin"
        break
    fi
done

# Prefer system tools when Cargo installs a command with the same name.
if [ -d "$HOME/.cargo/bin" ]; then
    case ":$PATH:" in
        *":$HOME/.cargo/bin:"*) ;;
        *) PATH="${PATH:+$PATH:}$HOME/.cargo/bin" ;;
    esac
fi

export PATH
unset -f _dotfiles_prepend_path
unset _dotfiles_brew
