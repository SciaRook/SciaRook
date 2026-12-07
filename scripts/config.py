GITHUB_USER = "SciaRook"
HANDLE_LEFT = "scia"
HANDLE_RIGHT = "rook"

# "Uptime" source
# BIRTHDAY -> (year, month, day)
# None -> from GitHub account date
BIRTHDAY = None

INCLUDE_PRIVATE = True

# Info
SECTIONS = [
    ("host", [
        ("OS", "Arch Linux, Windows 11"),
        ("Uptime", "{uptime}"),
        ("Shell", "zsh + tmux"),
        ("Editor", "Neovim, VS Code"),
        ("Terminal", "Alacritty"),
    ]),
    ("stack", [
        ("Languages.Primary", "Rust, TypeScript"),
        ("Languages.Also", "Python, Kotlin, Bash"),
        ("Frameworks", "Tauri v2, React"),
        ("Security", "Burp Suite, ffuf, Ghidra"),
        ("Languages.Real", "English"),
    ]),
    ("projects", [
        ("Current", "RedString (private)"),
        ("Public", "zizz - a sleep you can watch"),
        ("Interests", "appsec, CLI tooling, reversing"),
    ]),
    ("contact", [
        ("GitHub", "@" + GITHUB_USER),
        ("LinkedIn", "scia-craven"),
    ]),
    ("stats", [
        ("Repos", "{repos} {{contributed to {contributed}}}"),
        ("Stars", "{stars}"),
        ("Commits", "{commits}"),
        ("Followers", "{followers}"),
        ("Lines of code", "{loc} {{+{loc_added}, -{loc_deleted}}}"),
    ]),
]

# Style
FONT_SIZE = 13
LINE_HEIGHT = 19
INFO_COLUMNS = 54
GUTTER = 5
PADDING = 22
TITLE_BAR = 30
WINDOW_TITLE = "scia@rook: ~"

THEMES = {
    "dark": {
        "bg":      "#0d1117",
        "chrome":  "#161b22",
        "border":  "#30363d",
        "art":     "#f85149",
        "label":   "#58a6ff",
        "dots":    "#30363d",
        "value":   "#c9d1d9",
        "accent":  "#f0883e",
        "section": "#8b949e",
        "user":    "#3fb950",
        "at":      "#8b949e",
        "plus":    "#3fb950",
        "minus":   "#f85149",
    },
    "light": {
        "bg":      "#ffffff",
        "chrome":  "#f6f8fa",
        "border":  "#d0d7de",
        "art":     "#cf222e",
        "label":   "#0969da",
        "dots":    "#d0d7de",
        "value":   "#1f2328",
        "accent":  "#bc4c00",
        "section": "#656d76",
        "user":    "#1a7f37",
        "at":      "#656d76",
        "plus":    "#1a7f37",
        "minus":   "#cf222e",
    },
}
