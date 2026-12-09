'use strict';

const API = 'index.php';

const links = document.querySelector('.links');
const err = document.querySelector('.err');
const toolbar = document.querySelector('.toolbar');
const count = document.querySelector('.toolbar__count');
const only = document.querySelector('.toolbar__box');
const blocks = {
  auditions: document.querySelector('[data-block="auditions"]'),
  samples: document.querySelector('[data-block="samples"]'),
};

const player = new Audio();
let active = null;

function fmtBytes(bytes) {
  return bytes >= 1e6
    ? (bytes / 1e6).toFixed(1) + ' MB'
    : Math.max(1, Math.round(bytes / 1e3)) + ' KB';
}

function fmtTime(seconds) {
  if (!Number.isFinite(seconds)) {
    return '—';
  }

  const s = Math.floor(seconds);
  return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
}

function fmtDate(iso) {
  const d = new Date(iso);

  if (Number.isNaN(d.getTime())) {
    return '—';
  }

  return d.toLocaleString(undefined, {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function showErr(text) {
  err.hidden = false;
  err.textContent = text;
}

function hideErr() {
  err.hidden = true;
  err.textContent = '';
}

function state(button, playing) {
  button.textContent = playing ? '❚❚' : '▶';
}

function showTime() {
  if (active) {
    active.time.textContent = fmtTime(player.currentTime) + ' / ' + fmtTime(player.duration);
  }
}

function stop() {
  if (!active) {
    return;
  }

  player.pause();
  state(active.button, false);
  active = null;
}

function fail(e) {
  showErr('could not play audio: ' + e.message);
  stop();
}

function togglePlay(file, row, button) {
  if (active && active.row === row) {
    if (player.paused) {
      player.play().catch(fail);
      state(button, true);
    } else {
      stop();
    }
    return;
  }

  stop();
  active = { file, row, button, time: row.querySelector('.row__time') };

  player.src = file.path;
  player.play().then(() => state(button, true), fail);
  showTime();
}

function paintOk(row, button, rated, file) {
  row.dataset.ok = file.ok ? '1' : '0';
  row.classList.toggle('row--ok', file.ok);
  button.classList.toggle('ok--on', file.ok);
  button.setAttribute('aria-pressed', String(file.ok));
  button.setAttribute('aria-label', (file.ok ? 'Unmark ' : 'Mark ') + file.name + ' as good');
  button.textContent = file.ok ? '✓ OK' : 'OK';
  rated.textContent = file.ok && file.at ? fmtDate(file.at) : '—';
}

async function toggleOk(file, row, button) {
  const next = !file.ok;
  const rated = row.querySelector('.row__rated');

  button.disabled = true;
  row.classList.add('row--saving');

  try {
    const res = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ path: file.path, ok: next }),
    });

    if (!res.ok) {
      throw new Error('HTTP ' + res.status);
    }

    const data = await res.json();
    file.ok = data.ok === true;
    file.at = data.at;
    paintOk(row, button, rated, file);
    hideErr();
  } catch (e) {
    showErr('could not save ' + file.name + ': ' + e.message);
  } finally {
    button.disabled = false;
    row.classList.remove('row--saving');
    refresh();
  }
}

function soundRow(file) {
  const row = document.createElement('tr');
  row.className = 'row';

  const okCell = document.createElement('td');
  okCell.className = 'row__ok';

  const ok = document.createElement('button');
  ok.type = 'button';
  ok.className = 'ok';

  const soundCell = document.createElement('td');
  const sound = document.createElement('div');
  sound.className = 'sound';

  const play = document.createElement('button');
  play.type = 'button';
  play.className = 'row__play';
  play.setAttribute('aria-label', 'Play ' + file.name);
  play.textContent = '▶';

  const name = document.createElement('a');
  name.className = 'row__name';
  name.href = file.path;
  name.textContent = file.name;

  const size = document.createElement('td');
  size.className = 'row__size';
  size.textContent = fmtBytes(file.bytes);

  const time = document.createElement('td');
  time.className = 'row__time';

  const rated = document.createElement('td');
  rated.className = 'row__rated';

  ok.addEventListener('click', () => toggleOk(file, row, ok));
  play.addEventListener('click', () => togglePlay(file, row, play));

  okCell.append(ok);
  sound.append(play, name);
  soundCell.append(sound);
  row.append(okCell, soundCell, size, time, rated);

  paintOk(row, ok, rated, file);
  return row;
}

function refresh() {
  const filter = only.checked;
  let total = 0;
  let approved = 0;

  for (const block of Object.values(blocks)) {
    const rows = [...block.querySelectorAll('.row')];
    let shown = 0;
    let okRows = 0;

    for (const row of rows) {
      const isOk = row.dataset.ok === '1';
      row.hidden = filter && !isOk;

      if (isOk) {
        okRows++;
      }

      if (!row.hidden) {
        shown++;
      }
    }

    const title = block.querySelector('.block__title');
    const label = title.dataset.label
      + (block === blocks.samples ? ' · audition samples' : '');
    title.textContent = label + ' · ' + rows.length
      + (okRows ? ' · ' + okRows + ' OK' : '');

    block.hidden = rows.length === 0 || shown === 0;
    total += rows.length;
    approved += okRows;
  }

  count.textContent = total + ' sounds · ' + approved + ' OK';

  if (active && active.row.hidden) {
    stop();
  }
}

function render(block, files) {
  const body = block.querySelector('tbody');
  body.replaceChildren(...files.map(soundRow));
}

function pageLink(page) {
  const li = document.createElement('li');

  const a = document.createElement('a');
  a.className = 'links__item';
  a.href = page.name;

  const name = document.createElement('span');
  name.className = 'links__name';
  name.textContent = page.name;

  const note = document.createElement('span');
  note.className = 'links__note';
  note.textContent = page.note;

  a.append(name, note);
  li.append(a);
  return li;
}

async function load() {
  try {
    const res = await fetch(API, { headers: { Accept: 'application/json' } });

    if (!res.ok) {
      throw new Error('HTTP ' + res.status);
    }

    const data = await res.json();

    if (data.personas) {
      for (const page of data.pages) {
        if (page.name === 'voices.json') {
          page.note += ' · ' + data.personas + ' personas';
        }
      }
    }

    if (!data.samples.length) {
      showErr('no audition MP3s in this project yet: render them with '
        + 'make_samples.py, then mark each voice OK after listening.');
    }

    links.replaceChildren(...data.pages.map(pageLink));
    render(blocks.auditions, data.auditions);
    render(blocks.samples, data.samples);
    toolbar.hidden = false;
    refresh();
  } catch (e) {
    showErr('could not load files: ' + e.message);
  }
}

player.addEventListener('timeupdate', showTime);
player.addEventListener('ended', stop);
player.addEventListener('error', () => fail(new Error('unreadable file')));
only.addEventListener('change', refresh);

load();
