# appshots — Screenshot any web app for your README

Reusable CLI tool to capture screenshots of any locally-running web app. Drop an `appshots.yml` config into any project and run `appshots`.

## Install

```bash
pip install git+https://github.com/caprion/appshots.git
appshots --install-browser   # one-time, downloads Chromium
```

## Usage

1. Add an `appshots.yml` to your project root (see below)
2. Start your app server
3. Run:

```bash
appshots                        # uses ./appshots.yml
appshots -c path/to/config.yml  # custom config path
appshots --base-url http://localhost:3000  # override URL
```

## Config format (`appshots.yml`)

```yaml
base_url: "http://127.0.0.1:8000"
output_dir: "./screenshots"
viewport: { width: 1280, height: 800 }
wait_after_load: 1000          # ms to wait after page load
dark_mode: false               # emulate prefers-color-scheme: dark

shots:
  - name: "01-home"
    description: "Landing page"
    # No actions = just screenshot the page

  - name: "02-browse"
    description: "Browse categories"
    actions:
      - click: "nav button:nth-child(1)"
      - wait: 500

  - name: "03-detail"
    description: "Detail view"
    actions:
      - click: "nav button:nth-child(1)"
      - wait: 500
      - click: ".card:first-child"
      - wait: 1000

  - name: "04-form"
    description: "Filled form"
    actions:
      - click: "nav button:nth-child(4)"
      - type: { selector: "#input-field", text: "Hello world" }
      - click: "#submit-btn"
      - wait: 2000

  - name: "05-chat"
    description: "Chat interaction"
    actions:
      - click: "nav button:nth-child(5)"
      - type: { selector: "#chat-input", text: "Hi there!" }
      - press: "Enter"
      - wait: 3000
```

### Action types

| Action | Format | Description |
|--------|--------|-------------|
| `click` | `click: "selector"` | Click an element |
| `type` | `type: { selector: "sel", text: "value" }` | Type text into input |
| `press` | `press: "Enter"` | Press a keyboard key |
| `wait` | `wait: 1000` | Wait N milliseconds |
| `js` | `js: "doSomething()"` | Execute JavaScript |
| `scroll` | `scroll: { x: 0, y: 500 }` | Scroll the page |
| `navigate` | `navigate: "/other-page"` | Go to a different path |
| `screenshot_element` | `screenshot_element: ".selector"` | Screenshot only that element |
| `hover` | `hover: "selector"` | Hover over an element |

## Output

Screenshots saved as PNG to `output_dir` (default `./screenshots/`). File names come from the `name` field + `.png`.

## Use in any project

```
my-project/
├── appshots.yml       ← just add this
├── screenshots/       ← generated
│   ├── 01-home.png
│   └── 02-browse.png
├── README.md
└── ...
```

## Used by

- [SpokenKannada](https://github.com/caprion/spokenKannada) — Learn Bangalore spoken Kannada (7 screenshots across 5 tabs)

## License

MIT
