---
name: web-app
description: Build and structure web applications with strict separation of HTML, CSS, JavaScript, and server-side code files, one directory per page, event-driven classic JavaScript functions, POST-only server requests, and plain procedural server handlers in any server-side language (PHP, Python, Node.js, Ruby, Go, Java, C#, Perl, Tcl, Lua on OpenResty). Use when the user asks to create, scaffold, refactor, or add features to a web app or multi-page web project, without requiring a specific backend language.
---

# Web App Architecture

Build and maintain web applications using strict language separation, one directory per page, event-driven classic JavaScript, POST-only requests, and plain procedural server handlers — in **any** server-side language.

## When to Use

- Creating a new web application from scratch (any backend language)
- Adding a new page, feature, or endpoint to an existing web project
- Refactoring mixed HTML/JS/CSS/server-code files into clean, modular files
- Porting an app between backend languages (the page structure stays identical)

## Core Rules

### Strict Language Separation (Zero Mixing)

- **HTML (`.html`)**: Markup only. Never write inline `<style>` tags, inline `style="..."` attributes, inline `<script>` tags, inline `on*` event attributes (`onclick`, `onsubmit`, etc.), or server-side template blocks (`<?php ... ?>`, `{{ }}`, `{% %}`, `<% %>`, `#{}`, `${}`) inside `.html` files.
- **CSS (`.css`)**: Styles only. Link externally via `<link rel="stylesheet" href="...">`.
- **JavaScript (`.js`)**: Client logic only. Load externally via `<script src="..." defer></script>`. Never embed server-code tags or CSS rules inside `.js` files.
- **Server code (`.php`, `.py`, `.js` on the server, `.rb`, `.go`, `.java`, `.cs`, `.pl`, `.tcl`, `.lua` on OpenResty, ...)**: Server logic and JSON/data responses only. Never echo or embed raw HTML, CSS, or JavaScript strings inside a server handler file.

The server file extension is the only thing that changes between backends. Everything else — file names, directory layout, request shape, response shape — stays the same.

### Directory & File Structure

Keep the entry page (`index.html`, `index.css`, `index.js`, `index.<server-ext>`) in the project root directory. Give **every other page its own directory** in the project root — no shared wrapper directory — containing exactly four files that share the page's name: one `.html`, one `.css`, one `.js`, and one server handler file:

```text
project-root/
├── index.html
├── index.css
├── index.js
├── index.<server-ext>
├── login/
│   ├── login.html
│   ├── login.css
│   ├── login.js
│   └── login.<server-ext>
└── dashboard/
    ├── dashboard.html
    ├── dashboard.css
    ├── dashboard.js
    └── dashboard.<server-ext>
```

`<server-ext>` is whatever the chosen backend uses — e.g. `login.php`, `login.py`, `login.js`, `login.rb`, `login.go`, `login.java`, `login.cs`, `login.pl`, `login.tcl`, `login.lua`. Pick one language for the whole project and never mix backends inside it.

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
  xhr.open('POST', 'login.php', true);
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

### POST-Only Requests & Plain Procedural Server Handlers (Old Style Only)

- **POST Only**: Every server request from JavaScript MUST use HTTP POST (`xhr.open('POST', ...)`). Never send GET, PUT, DELETE, or query-string action requests. Reject any non-POST request in the server handler (`$_SERVER['REQUEST_METHOD'] !== 'POST'` in PHP, `request.method != 'POST'` in Python, `req.method !== 'POST'` in Node, `env['REQUEST_METHOD'] != 'POST'` in Ruby, `r.Method != "POST"` in Go, `ngx.req.get_method() ~= 'POST'` in Lua/OpenResty, etc.).
- **Plain Procedural Server Code**: Write classic procedural server code only — no classes, no namespaces/modules-as-objects, no traits, no dependency-injection frameworks, no ORM magic, no type annotations on function parameters or return values, no arrow/lambda function chains.
  - **PHP**: `array(...)` not `[...]`, `isset(...) ? ... : ...` not `??`, `function name($param)` with no type hints, `$_POST` form parameters (never `php://input` JSON streams), no `match` expressions.
  - **Python**: plain `def name(data):` functions in one script, `dict(...)`/`{}` literals only for data, `data.get('x', '')` for defaults, `json.dumps(...)` for responses, no `@decorators`, no classes, no FastAPI/Flask blueprints-as-classes.
  - **Node.js**: `function name(data) { ... }` (no arrow functions), `var` (no `let`/`const`), `require(...)` (no ESM `import`), callbacks or plain synchronous returns, no `class`, no TypeScript.
  - **Ruby**: plain `def name(data)` functions, `if/else`, `data['x'] || ''`, `JSON.generate(...)`, no classes, no blocks-heavy DSLs.
  - **Go**: plain `func name(data map[string]string)` helpers, `if`/`switch`, `encoding/json`, no structs-as-DTOs for request parsing, no interfaces.
  - **Lua (OpenResty)**: one `content_by_lua_file` script per page, plain global `function name(data)` handlers defined before the router runs, `ngx.req.read_body()` + `ngx.req.get_post_args()` for form fields, `cjson.encode(...)` for responses, `ngx.say(...)` for output, `x or ''` for defaults, no metatables-as-classes, no Lapis/Sailor/Kong-style frameworks.
  - **Java / C# / Perl / Tcl**: one procedural entry point, plain named helper functions/methods, no annotation-heavy frameworks, no DI containers.
  - **All languages**: read form parameters from the request body (`application/x-www-form-urlencoded`), never from a JSON body stream.
- **Function-Routed**: Every server handler file must read the `action` parameter, dispatch to a dedicated named function via `switch`/`if-else`, and return `application/json`. Never execute business logic in the global/module scope.

PHP:
```php
<?php
header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(array('status' => 'error', 'message' => 'POST requests only'));
    exit;
}

$action = isset($_POST['action']) ? $_POST['action'] : '';

switch ($action) {
    case 'login':
        handleLogin($_POST);
        break;
    default:
        http_response_code(400);
        echo json_encode(array('status' => 'error', 'message' => 'Unknown action'));
        break;
}

function handleLogin($data) {
    $username = isset($data['username']) ? trim($data['username']) : '';
    echo json_encode(array('status' => 'success', 'username' => $username));
}
?>
```

Python:
```python
import cgi
import json

def main():
    form = cgi.FieldStorage()
    if form.request_method != 'POST':
        print('Status: 405')
        print('Content-Type: application/json')
        print('')
        print(json.dumps({'status': 'error', 'message': 'POST requests only'}))
        return

    action = form.getfirst('action', '')
    data = {'action': action}
    for key in form.keys():
        data[key] = form.getfirst(key, '')

    print('Content-Type: application/json')
    print('')

    if action == 'login':
        handle_login(data)
    else:
        print(json.dumps({'status': 'error', 'message': 'Unknown action'}))

def handle_login(data):
    username = data.get('username', '').strip()
    print(json.dumps({'status': 'success', 'username': username}))

main()
```

Node.js:
```javascript
var http = require('http');
var querystring = require('querystring');

function sendJson(res, status, payload) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(payload));
}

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

function handleRequest(req, res) {
  if (req.method !== 'POST') {
    sendJson(res, 405, { status: 'error', message: 'POST requests only' });
    return;
  }
  var body = '';
  req.on('data', function (chunk) { body += chunk; });
  req.on('end', function () {
    var data = querystring.parse(body);
    sendJson(res, 200, route(data));
  });
}

http.createServer(handleRequest).listen(8080);
```

Lua (OpenResty, `content_by_lua_file login/login.lua;`):
```lua
local cjson = require "cjson"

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

ngx.header["Content-Type"] = "application/json"

if ngx.req.get_method() ~= "POST" then
    ngx.status = 405
    ngx.say(cjson.encode({ status = "error", message = "POST requests only" }))
    return ngx.exit(ngx.HTTP_OK)
end

ngx.req.read_body()
local data = ngx.req.get_post_args()

local result = route(data)
ngx.say(cjson.encode(result))
```

## Workflow

1. **Plan Pages**: Identify the `index` page and list every other page to create, each in its own directory named after the page (`login/`, `dashboard/`, ...). Confirm the single server-side language for the project.
2. **Generate HTML**: Write clean semantic markup in `<page>.html` linking `<page>.css` and `<page>.js` with `defer`.
3. **Generate CSS**: Write all layout and component styles in `<page>.css`.
4. **Generate JS**: Write classic ES5 JS (`var`, `function`, `XMLHttpRequest`) attaching all DOM listeners on `DOMContentLoaded` and sending all server calls as POST requests to `<page>.<server-ext>` with an `action` field.
5. **Generate Server Handler**: Write plain procedural server code in the chosen language — enforce POST-only, route the `action` parameter to dedicated named functions, return JSON with the correct `Content-Type`. Use the language's plain/old-style idioms (see list above), never frameworks or classes.
6. **Verify**: Confirm no `.html` file contains server tags, JS, or CSS; no server handler outputs HTML; every non-index page has its own directory with its 4 files; every JS function uses ES5 syntax and connects to an event; every request is POST; every handler routes `action` and uses plain procedural syntax with no classes or type hints.

## Gotchas

- **Relative Asset Paths**: A page inside its own directory loads assets and its handler from that same directory (`href="login.css"`, `src="login.js"`, `xhr.open('POST', 'login.<ext>', true)`). Navigation links must account for depth: from `login/login.html` to `index.html` use `../index.html`, and to a sibling page use `../dashboard/dashboard.html`. From the root `index.html`, link down with `login/login.html`.
- **Server Rendering HTML Temptation**: Do not use the server language's templating, `include`, or `echo`/`print` to render HTML templates. Keep pages static `.html` files that hydrate dynamic data via POST `XMLHttpRequest` calls to their companion handler.
- **Body Parsing Per Language**: Read `application/x-www-form-urlencoded` body fields in the language's idiomatic way (`$_POST`, `cgi.FieldStorage()`, `querystring.parse`, `CGI.parse`, `r.ParseForm()`, `request.getParameter(...)`), never a raw JSON body. If the runtime does not expose a form parser, decode the body manually with the language's URL-decoding function.
- **Language Runtime Entry**: Some languages need a routing entry (Node `http.createServer`, Python WSGI/CGI, Go `http.HandleFunc`, Java servlet mapping). Keep that entry thin: it must only forward to the same `action` router and never hold business logic.
- **Lua / OpenResty Mapping**: Each page's `.lua` file is the target of `content_by_lua_file`; nginx serves `.html`, `.css`, and `.js` as static files and only routes the handler path (`location = /login/login.lua`) to Lua. Keep the nginx config outside the page directories, and never let `content_by_lua_block` inline HTML or JS — the `.lua` file returns JSON only.
- **One Backend Only**: Never mix two server languages in one project, and never add a second request style (no GET endpoints, no JSON-body endpoints) alongside the POST/action style.
- **Porting**: When porting from PHP to another language, keep the same directory tree, file base names, `action` names, and JSON field names so the `.js` files only need their request URL extension changed.
