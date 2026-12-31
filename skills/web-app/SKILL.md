---
name: web-app
description: Build and structure web applications with strict separation of HTML, CSS, JavaScript, and server-side code files, one directory per page (each page's markup always named index.html), event-driven classic JavaScript functions, POST-only API requests, small single-task requests (one request → one action → one function → one task, client-side loops instead of batch endpoints), an api/ directory holding one procedural handler per page plus api/inc for shared server code, in any server-side language (PHP, Python, Node.js, Ruby, Go, Java, C#, Perl, Tcl, Lua on OpenResty). Use when the user asks to create, scaffold, refactor, or add features to a web app or multi-page web project, without requiring a specific backend language.
---

# Web App Architecture

Build and maintain web applications using strict language separation, one directory per page, event-driven classic JavaScript, POST-only API requests, and plain procedural server handlers kept in `api/` — in **any** server-side language.

## When to Use

- Creating a new web application from scratch (any backend language)
- Adding a new page, feature, or endpoint to an existing web project
- Refactoring mixed HTML/JS/CSS/server-code files into clean, modular files
- Porting an app between backend languages (the page and API structure stays identical)

## Core Rules

### Strict Language Separation (Zero Mixing)

- **HTML (`.html`)**: Markup only. Never write inline `<style>` tags, inline `style="..."` attributes, inline `<script>` tags, inline `on*` event attributes (`onclick`, `onsubmit`, etc.), or server-side template blocks (`<?php ... ?>`, `{{ }}`, `{% %}`, `<% %>`, `#{}`, `${}`) inside `.html` files.
- **CSS (`.css`)**: Styles only. Link externally via `<link rel="stylesheet" href="...">`.
- **JavaScript (`.js`)**: Client logic only. Load externally via `<script src="..." defer></script>`. Never embed server-code tags or CSS rules inside `.js` files.
  - **One exception**: a `.js` file MAY contain a small amount of HTML markup when genuinely necessary — e.g. building a small DOM fragment, a table row, or an empty-state message to insert into the page. Keep it minimal, never embed server-code tags or CSS rules, and prefer DOM APIs (`createElement`, `textContent`) where practical.
- **Server code (`.php`, `.py`, `.js` on the server, `.rb`, `.go`, `.java`, `.cs`, `.pl`, `.tcl`, `.lua` on OpenResty, ...)**: Server logic and JSON/data responses only. Never echo or embed raw HTML, CSS, or JavaScript strings inside a server handler file. All server files live under `api/`.

The server file extension is the only thing that changes between backends. Everything else — file names, directory layout, request shape, response shape — stays the same.

### Directory & File Structure

Keep the entry page (`index.html`, `index.css`, `index.js`) in the project root directory. Give **every other page its own directory** in the project root — no shared wrapper directory — containing one `.html`, one `.css`, and one `.js` file. The page's markup file is **always named `index.html`**; the CSS and JS files carry the page's name. All server handlers live in a single top-level `api/` directory, one handler per page named after the page, with shared server helpers in `api/inc/`:

```text
project-root/
├── index.html
├── index.css
├── index.js
├── api/
│   ├── inc/
│   │   └── common.<server-ext>        (shared helpers, include-only)
│   ├── index.<server-ext>
│   ├── login.<server-ext>
│   └── dashboard.<server-ext>
├── login/
│   ├── index.html
│   ├── login.css
│   └── login.js
└── dashboard/
    ├── index.html
    ├── dashboard.css
    └── dashboard.js
```

`<server-ext>` is whatever the chosen backend uses — e.g. `.php`, `.py`, `.js`, `.rb`, `.go`, `.java`, `.cs`, `.pl`, `.tcl`, `.lua`. Pick one language for the whole project and never mix backends inside it.

- Page directories are static only: `.html`, `.css`, `.js`. No server code in a page directory.
- `api/<page>.<server-ext>` is the handler for that page. The root page's handler is `api/index.<server-ext>`.
- `api/inc/` holds shared server code (helpers such as `send_json`, `require_post`, `read_action`, validation, storage). Page handlers include/require it; nothing in `api/inc/` is ever requested directly by the browser and it outputs nothing on its own.

### Event-Driven Classic JavaScript (Old Style Only)

Write classic ES5-style JavaScript only:

- Use `var` (never `let` or `const`).
- Use standard `function name(...) { ... }` declarations (never arrow functions `=>`).
- Use string concatenation `+` (never template literals).
- Use `XMLHttpRequest` (never `fetch` or `async/await`).
- Use `JSON.parse` / `JSON.stringify`.

Every JavaScript function must be bound to and triggered by a DOM or browser event (`DOMContentLoaded`, `click`, `submit`, `input`, `change`, etc.) via `addEventListener` (or called directly by an event handler). Never leave loose, unattached top-level execution code or unreferenced dead functions.

```javascript
document.addEventListener('DOMContentLoaded', initPage);

function initPage() {
  var form = document.getElementById('login-form');
  if (form) {
    form.addEventListener('submit', handleLoginSubmit);
  }
}

function handleLoginSubmit(event) {
  event.preventDefault();
  var xhr = new XMLHttpRequest();
  xhr.open('POST', '../api/login.php', true);
  xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
  xhr.onreadystatechange = function () {
    if (xhr.readyState === 4 && xhr.status === 200) {
      var response = JSON.parse(xhr.responseText);
      handleLoginResponse(response);
    }
  };
  var username = document.getElementById('username').value;
  xhr.send('action=login&username=' + encodeURIComponent(username));
}
```

### POST-Only API Requests & Plain Procedural Server Handlers (Old Style Only)

- **POST Only for API requests**: Every request from JavaScript to an `api/` handler MUST use HTTP POST (`xhr.open('POST', ...)`). Never send GET, PUT, DELETE, or query-string action requests to an API handler. Reject any non-POST request in the server handler (`$_SERVER['REQUEST_METHOD'] !== 'POST'` in PHP, `request.method != 'POST'` in Python, `req.method !== 'POST'` in Node, `env['REQUEST_METHOD'] != 'POST'` in Ruby, `r.Method != "POST"` in Go, `ngx.req.get_method() ~= 'POST'` in Lua/OpenResty, etc.). Static assets (`.html`, `.css`, `.js`) are served normally by the web server; the POST-only rule applies to `api/` requests only.
- **Plain Procedural Server Code**: Write classic procedural server code only — no classes, no namespaces/modules-as-objects, no traits, no dependency-injection frameworks, no ORM magic, no type annotations on function parameters or return values, no arrow/lambda function chains.
  - **PHP**: `array(...)` not `[...]`, `isset(...) ? ... : ...` not `??`, `function name($param)` with no type hints, `$_POST` form parameters (never `php://input` JSON streams), no `match` expressions.
  - **Python**: plain `def name(data):` functions in one script, `dict(...)`/`{}` literals only for data, `data.get('x', '')` for defaults, `json.dumps(...)` for responses, no `@decorators`, no classes, no FastAPI/Flask blueprints-as-classes.
  - **Node.js**: `function name(data) { ... }` (no arrow functions), `var` (no `let`/`const`), `require(...)` (no ESM `import`), callbacks or plain synchronous returns, no `class`, no TypeScript.
  - **Ruby**: plain `def name(data)` functions, `if/else`, `data['x'] || ''`, `JSON.generate(...)`, no classes, no blocks-heavy DSLs.
  - **Go**: plain `func name(data map[string]string)` helpers, `if`/`switch`, `encoding/json`, no structs-as-DTOs for request parsing, no interfaces.
  - **Lua (OpenResty)**: one `content_by_lua_file` script per page in `api/`, plain global `function name(data)` handlers defined before the router runs, `ngx.req.read_body()` + `ngx.req.get_post_args()` for form fields, `cjson.encode(...)` for responses, `ngx.say(...)` for output, `x or ''` for defaults, no metatables-as-classes, no Lapis/Sailor/Kong-style frameworks.
  - **Java / C# / Perl / Tcl**: one procedural entry point, plain named helper functions/methods, no annotation-heavy frameworks, no DI containers.
  - **All languages**: read form parameters from the request body (`application/x-www-form-urlencoded`), never from a JSON body stream.
- **Function-Routed**: Every API handler file must read the `action` parameter, dispatch to a dedicated named function via `switch`/`if-else`, and return `application/json`. Never execute business logic in the global/module scope. Shared helpers (POST guard, JSON response, action reading, validation) belong in `api/inc/common.<server-ext>` and are included by each handler.
- **One Request = One Function = One Task**: Every request must be **small** and do exactly **one** thing. One request maps to one `action`, which maps to one named server function performing one task. Never create multi-task actions or batch/"save all" endpoints (`save_all`, `save_items`, `delete_selected`, `bulk_update`, ...). When a user action touches many items, the **client loops** and sends one small request per item — each handled by that item's single-task server function. Fan-out lives in the client, never in a batch endpoint.

Client loops over items and posts one request per item:
```javascript
function saveAllItems(items) {
  for (var i = 0; i < items.length; i++) {
    saveItem(items[i]);
  }
}

function saveItem(item) {
  var xhr = new XMLHttpRequest();
  xhr.open('POST', '../api/items.php', true);
  xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
  xhr.onreadystatechange = function () {
    if (xhr.readyState === 4 && xhr.status === 200) {
      handleSaveItemResponse(JSON.parse(xhr.responseText));
    }
  };
  xhr.send('action=save_item&id=' + encodeURIComponent(item.id) + '&name=' + encodeURIComponent(item.name));
}
```

Server handler has a single-item function only — no `save_all` case:
```php
switch ($action) {
    case 'save_item':
        handle_save_item($_POST);
        break;
    default:
        send_json(400, array('status' => 'error', 'message' => 'Unknown action'));
        break;
}

function handle_save_item($data) {
    $id = isset($data['id']) ? trim($data['id']) : '';
    $name = isset($data['name']) ? trim($data['name']) : '';
    send_json(200, array('status' => 'success', 'id' => $id, 'name' => $name));
}
```

PHP — `api/inc/common.php`:
```php
<?php
function send_json($status_code, $payload) {
    http_response_code($status_code);
    header('Content-Type: application/json');
    echo json_encode($payload);
}

function require_post() {
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        send_json(405, array('status' => 'error', 'message' => 'POST requests only'));
        exit;
    }
}
?>
```

PHP — `api/login.php`:
```php
<?php
require __DIR__ . '/inc/common.php';

require_post();

$action = isset($_POST['action']) ? $_POST['action'] : '';

switch ($action) {
    case 'login':
        handle_login($_POST);
        break;
    default:
        send_json(400, array('status' => 'error', 'message' => 'Unknown action'));
        break;
}

function handle_login($data) {
    $username = isset($data['username']) ? trim($data['username']) : '';
    send_json(200, array('status' => 'success', 'username' => $username));
}
?>
```

Python — `api/inc/common.py`:
```python
import json

def send_json(payload):
    print('Content-Type: application/json')
    print('')
    print(json.dumps(payload))

def require_post(form):
    if form.request_method != 'POST':
        print('Status: 405')
        send_json({'status': 'error', 'message': 'POST requests only'})
        return False
    return True

def read_data(form):
    data = {}
    for key in form.keys():
        data[key] = form.getfirst(key, '')
    return data
```

Python — `api/login.py`:
```python
import cgi
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inc'))
import common

def main():
    form = cgi.FieldStorage()
    if not common.require_post(form):
        return
    data = common.read_data(form)
    action = data.get('action', '')
    if action == 'login':
        handle_login(data)
    else:
        common.send_json({'status': 'error', 'message': 'Unknown action'})

def handle_login(data):
    username = data.get('username', '').strip()
    common.send_json({'status': 'success', 'username': username})

main()
```

Node.js — `api/inc/common.js`:
```javascript
function sendJson(res, status, payload) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(payload));
}

function parseBody(req, callback) {
  var body = '';
  req.on('data', function (chunk) { body += chunk; });
  req.on('end', function () { callback(querystring.parse(body)); });
}

var querystring = require('querystring');

module.exports = { sendJson: sendJson, parseBody: parseBody };
```

Node.js — `api/login.js`:
```javascript
var common = require('./inc/common');

function handleLogin(data) {
  var username = (data.username || '').trim();
  return { status: 'success', username: username };
}

function route(data) {
  switch (data.action) {
    case 'login':
      return handleLogin(data);
    default:
      return { status: 'error', message: 'Unknown action' };
  }
}

function handle(req, res) {
  if (req.method !== 'POST') {
    common.sendJson(res, 405, { status: 'error', message: 'POST requests only' });
    return;
  }
  common.parseBody(req, function (data) {
    common.sendJson(res, 200, route(data));
  });
}

module.exports = { handle: handle };
```

Node.js needs a thin runtime entry (e.g. root `server.js`) that maps `/api/<page>` to `api/<page>.js` and calls `handle(req, res)` — it holds no business logic.

Lua (OpenResty) — `api/inc/common.lua`:
```lua
local cjson = require "cjson"

function send_json(payload)
    ngx.header["Content-Type"] = "application/json"
    ngx.say(cjson.encode(payload))
end

function require_post()
    if ngx.req.get_method() ~= "POST" then
        ngx.status = 405
        send_json({ status = "error", message = "POST requests only" })
        return false
    end
    return true
end
```

Lua (OpenResty) — `api/login.lua` (`location = /api/login.lua { content_by_lua_file api/login.lua; }`):
```lua
package.path = package.path .. ";" .. ngx.config.prefix() .. "api/inc/?.lua"
require "common"

function handle_login(data)
    local username = (data.username or ""):match("^%s*(.-)%s*$")
    return { status = "success", username = username }
end

function route(data)
    if data.action == "login" then
        return handle_login(data)
    end
    return { status = "error", message = "Unknown action" }
end

if not require_post() then
    return
end

ngx.req.read_body()
local data = ngx.req.get_post_args()
send_json(route(data))
```

## Workflow

1. **Plan Pages**: Identify the `index` page and list every other page to create, each in its own directory named after the page (`login/`, `dashboard/`, ...). Confirm the single server-side language for the project.
2. **Generate HTML**: Write clean semantic markup in `index.html` (root) or `<page>/index.html` linking `<page>.css` and `<page>.js` with `defer`.
3. **Generate CSS**: Write all layout and component styles in `<page>.css`.
4. **Generate JS**: Write classic ES5 JS (`var`, `function`, `XMLHttpRequest`) attaching all DOM listeners on `DOMContentLoaded` and sending all API calls as POST requests to `../api/<page>.<server-ext>` (root: `api/index.<server-ext>`) with an `action` field. Any HTML inside JS must stay minimal.
5. **Generate Shared Helpers**: Write `api/inc/common.<server-ext>` with the POST guard, JSON response helper, and action reader as plain procedural functions.
6. **Generate API Handlers**: Write plain procedural server code in `api/<page>.<server-ext>` for each page — include the shared helper, enforce POST-only, route the `action` parameter to dedicated named functions, return JSON with the correct `Content-Type`. Use the language's plain/old-style idioms (see list above), never frameworks or classes.
7. **Verify**: Confirm no `.html` file contains server tags, JS, or CSS; no server handler outputs HTML; every non-index page has its own directory with `index.html`, `<page>.css`, `<page>.js`; every handler lives in `api/` with a matching page name; shared code lives in `api/inc/`; every JS function uses ES5 syntax and connects to an event; every API request is POST; every request is small and single-task (one request → one action → one function → one task; no batch/"save all" actions, client loops instead); every handler routes `action` and uses plain procedural syntax with no classes or type hints.

## Gotchas

- **Relative Paths**: A page inside its own directory loads its own assets directly (`href="login.css"`, `src="login.js"`) and reaches its handler as `xhr.open('POST', '../api/login.php', true)`. The root page reaches its handler as `xhr.open('POST', 'api/index.php', true)`. Navigation links account for depth: from `login/index.html` to the root use `../index.html`, to a sibling page `../dashboard/index.html`; from the root link down with `login/index.html`.
- **Page Markup Is Always `index.html`**: Inside a page directory the HTML file is `index.html`, not `<page>.html`; only the CSS and JS files carry the page name (`login.css`, `login.js`). The root page is also `index.html`.
- **Server Code Never Sits Beside Pages**: Page directories are static-only. All handlers live under `api/`, one per page named after the page; never drop a `.php`/`.py`/etc. file next to `index.html`.
- **`api/inc` Is Include-Only**: Shared files in `api/inc/` are loaded by handlers via include/require and must never be reachable as endpoints (no router, no output on their own; deny direct web access to `api/inc/` in the server config when possible).
- **No Batch Endpoints**: Never add a server function that loops over many items (`save_all`, `delete_selected`, `bulk_update`, `sync_all`). One request does one task for one item; the client loops and issues one small request per item. Keep each request payload small — send only the fields that single task needs.
- **Server Rendering HTML Temptation**: Do not use the server language's templating, `include`, or `echo`/`print` to render HTML templates. Keep pages static `.html` files that hydrate dynamic data via POST `XMLHttpRequest` calls to their `api/` handler.
- **Body Parsing Per Language**: Read `application/x-www-form-urlencoded` body fields in the language's idiomatic way (`$_POST`, `cgi.FieldStorage()`, `querystring.parse`, `CGI.parse`, `r.ParseForm()`, `request.getParameter(...)`), never a raw JSON body. If the runtime does not expose a form parser, decode the body manually with the language's URL-decoding function.
- **Language Runtime Entry**: Some languages need a routing entry (Node `http.createServer`, Python WSGI/CGI, Go `http.HandleFunc`, Java servlet mapping). Keep that entry thin: it must only forward `/api/<page>` to the matching `api/<page>` handler and never hold business logic.
- **Lua / OpenResty Mapping**: Each handler in `api/<page>.lua` is the target of `content_by_lua_file`; nginx serves `.html`, `.css`, and `.js` as static files and only routes `/api/<page>.lua` to Lua. Shared helpers load from `api/inc/`; keep the nginx config outside the page directories, and never let `content_by_lua_block` inline HTML or JS — the `.lua` file returns JSON only.
- **One Backend Only**: Never mix two server languages in one project, and never add a second request style (no GET endpoints, no JSON-body endpoints) alongside the POST/action style. The POST-only rule governs `api/` requests; static file serving stays normal GET.
- **Porting**: When porting from PHP to another language, keep the same directory tree, page names, `api/` handler names, `action` names, and JSON field names so the `.js` files only need their request URL extension changed.
