# Dotfiles

## Bootstrap

On macOS, install [Homebrew](https://brew.sh/) and run the `brew shellenv`
command it prints. Then install chezmoi and Bitwarden CLI:

```sh
brew install chezmoi bitwarden-cli
```

On Debian x86-64:

```sh
sudo apt-get update
sudo apt-get install -y ca-certificates curl git unzip

mkdir -p "$HOME/bin"
export PATH="$HOME/bin:$PATH"

bw_zip=$(mktemp)
curl -fL 'https://bitwarden.com/download/?app=cli&platform=linux' -o "$bw_zip"
unzip -o "$bw_zip" bw -d "$HOME/bin"
rm -f "$bw_zip"
chmod 0755 "$HOME/bin/bw"

sh -c "$(curl -fsSL https://get.chezmoi.io)" -- -b "$HOME/bin"
```

## Install

```sh
chezmoi init https://github.com/bringhurst/dotfiles.git
```

The default history profile uses McFly if it is installed. On a personal
machine where you want Atuin, run `chezmoi edit-config` and add this setting
under `[data]`:

```toml
[data]
historyProfile = "personal"
```

Leave the setting unset on work machines. Open new terminals after applying a
profile change.

Review and apply the files that do not need Bitwarden:

```sh
chezmoi diff --skip-secrets --exclude scripts
chezmoi apply --skip-secrets --exclude scripts
```

Fetch Git and SSH files from Bitwarden. Run `bw login` once. Unlock before each
apply that needs the vault:

```sh
bw login
BW_SESSION=$(bw unlock --raw) && export BW_SESSION
chezmoi apply --exclude scripts
unset BW_SESSION
```

Preview and run package installation. The macOS script installs the history
tool selected by the profile. The Linux script handles Debian and Mariner
packages:

```sh
chezmoi diff --skip-secrets --include scripts
chezmoi apply --skip-secrets --include scripts
```

On Linux, install McFly from an approved package or run
`cargo install --locked mcfly` with Rust installed. For a personal Atuin
profile, install the [Atuin binary](https://docs.atuin.sh/cli/installation/).
The dotfiles set up the shell hooks. Run `atuin login` and `atuin sync` if you
want to sync that machine.

## SSH and GitHub

Use the SSH agent from your login session. macOS provides one through launchd.
On headless Linux, start one with `eval "$(ssh-agent -s)"` if no agent is
available. Load the key you need:

```sh
ssh-add -t 8h "$HOME/.ssh/keys/gh"  # personal
ssh-add -t 8h "$HOME/.ssh/keys/li"  # work
ssh-add -l
```

Install `direnv` and `gh` if they are missing. Run
`gh auth login --hostname github.com` once per account from outside both code
directories. Approve the `.envrc` files and check the accounts:

```sh
direnv allow "$HOME/code/gh"
direnv allow "$HOME/code/li"

direnv exec "$HOME/code/gh" gh api user --jq .login
direnv exec "$HOME/code/li" gh api user --jq .login
```

Add `source_up` to a repo's own `.envrc` to load the parent settings. Review
`.envrc` changes before running `direnv allow`. Run `direnv reload` after
changing saved credentials.

For an HTTPS command, load the directory token and pass the credential helper
on the command line:

```sh
direnv exec "$HOME/code/li" git -c credential.helper= \
    -c 'credential.helper=!gh auth git-credential' \
    ls-remote https://github.com/OWNER/REPO.git HEAD
```

## Maintain

Pull changes and review them before applying:

```sh
chezmoi update --apply=false
chezmoi diff --skip-secrets
```

Edit and apply one file:

```sh
chezmoi edit "$HOME/.vimrc"
chezmoi apply --skip-secrets --exclude scripts "$HOME/.vimrc"
```

Apply shell changes only. Open a new terminal to load them:

```sh
chezmoi apply --skip-secrets --exclude scripts \
    "$HOME/.config/shell" "$HOME/.bashenv" "$HOME/.bash_profile" \
    "$HOME/.bashrc" "$HOME/.bash-preexec.sh" "$HOME/.zshenv" \
    "$HOME/.zprofile" "$HOME/.zshrc"
```

Run the tests from the source checkout with Python 3, chezmoi, Bash, Zsh,
McFly, and Vim:

```sh
chezmoi cd
python3 -B -m unittest discover -s tests -v
```

Switch the checkout to an SSH remote once your GitHub key works:

```sh
chezmoi git -- remote set-url origin git@github.com:bringhurst/dotfiles.git
```

## History and editor files

Search the shell archive as text. It contains complete commands, including
any secrets typed on the command line. Do not source archive files. Keep copies
in approved storage:

```sh
history_dir="${XDG_STATE_HOME:-$HOME/.local/state}/shell-history"
du -sh "$history_dir"
grep -R -F -- 'trigger-build' "$history_dir"
```

Use SQLite to back up the McFly database:

```sh
(
    umask 077
    sqlite3 "$HOME/.mcfly/history.db" ".backup '$HOME/.mcfly/history-backup.db'"
)
```

Vim keeps recovery files under `${XDG_STATE_HOME:-$HOME/.local/state}/vim`.
Check `/var/tmp/jonb/vim` for old recovery files before removing that directory.
