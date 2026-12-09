<?php

declare(strict_types=1);

// PHP's built-in server serves index.php for directory requests, which would
// make "/sound/" return JSON instead of the page. Send directory requests to
// the HTML entry point; only real API calls get JSON.
$path = parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH) ?: '';

if ($path === '' || str_ends_with($path, '/')) {
    header('Location: index.html', true, 302);
    exit;
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

const DATA_DIR = __DIR__ . '/data';
const RATINGS = DATA_DIR . '/ratings.json';
const LOCK = DATA_DIR . '/ratings.lock';

/**
 * Every .mp3 directly inside $dir, with a web path prefixed by $prefix.
 *
 * @return list<array{name: string, path: string, bytes: int}>
 */
function mp3s(string $dir, string $prefix): array
{
    $files = [];

    foreach (scandir($dir) ?: [] as $entry) {
        $file = $dir . '/' . $entry;

        if (!is_file($file) || strtolower(pathinfo($entry, PATHINFO_EXTENSION)) !== 'mp3') {
            continue;
        }

        $files[] = [
            'name' => $entry,
            'path' => $prefix . rawurlencode($entry),
            'bytes' => filesize($file),
        ];
    }

    usort($files, static fn (array $a, array $b): int => strnatcasecmp($a['name'], $b['name']));

    return $files;
}

/**
 * @return array{auditions: list<array<string, mixed>>, samples: list<array<string, mixed>>}
 */
function audioGroups(): array
{
    // 'auditions' = loose MP3s in the project root (o1..o4 in the author's
    // checkout); 'samples' = the per-persona auditions under
    // samples/personas/, which is what this skill's project ships.
    return [
        'auditions' => mp3s(__DIR__, ''),
        'samples' => array_merge(
            mp3s(__DIR__ . '/samples', 'samples/'),
            mp3s(__DIR__ . '/samples/personas', 'samples/personas/'),
        ),
    ];
}

/**
 * @return array<string, array{ok: bool, at: string}>
 */
function loadRatings(): array
{
    if (!is_file(RATINGS)) {
        return [];
    }

    $raw = @file_get_contents(RATINGS);
    $data = is_string($raw) ? json_decode($raw, true) : null;

    return is_array($data) ? $data : [];
}

/**
 * @return string|null timestamp when marked OK, null when cleared
 */
function storeRating(string $path, bool $ok): ?string
{
    if (!is_dir(DATA_DIR) && !mkdir(DATA_DIR, 0700, true) && !is_dir(DATA_DIR)) {
        throw new RuntimeException('cannot create data dir');
    }

    $lock = fopen(LOCK, 'c');

    if ($lock === false) {
        throw new RuntimeException('cannot open ratings lock');
    }

    try {
        if (!flock($lock, LOCK_EX)) {
            throw new RuntimeException('cannot lock ratings');
        }

        $ratings = loadRatings();
        $at = null;

        if ($ok) {
            $at = gmdate('Y-m-d\TH:i:s\Z');
            $ratings[$path] = ['ok' => true, 'at' => $at];
        } else {
            unset($ratings[$path]);
        }

        $tmp = RATINGS . '.' . getmypid() . '.tmp';
        $json = json_encode($ratings, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);

        if (file_put_contents($tmp, $json . "\n") === false || !rename($tmp, RATINGS)) {
            @unlink($tmp);
            throw new RuntimeException('cannot write ratings');
        }
    } finally {
        flock($lock, LOCK_UN);
        fclose($lock);
    }

    return $at;
}

/**
 * Only real .mp3 files inside this directory may be rated.
 */
function isRateable(string $path): bool
{
    if (strtolower(pathinfo($path, PATHINFO_EXTENSION)) !== 'mp3') {
        return false;
    }

    $base = realpath(__DIR__);
    $real = realpath(__DIR__ . '/' . rawurldecode($path));

    return $base !== false
        && $real !== false
        && is_file($real)
        && str_starts_with($real, $base . DIRECTORY_SEPARATOR);
}

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

if ($method === 'POST') {
    $body = json_decode(file_get_contents('php://input') ?: '', true);
    $target = is_array($body) && is_string($body['path'] ?? null) ? $body['path'] : '';
    $ok = is_array($body) && ($body['ok'] ?? null) === true;

    if (!isRateable($target)) {
        http_response_code(400);
        echo json_encode(['error' => 'unknown sound']);
        exit;
    }

    try {
        $at = storeRating($target, $ok);
    } catch (Throwable $e) {
        http_response_code(500);
        echo json_encode(['error' => $e->getMessage()]);
        exit;
    }

    echo json_encode(['path' => $target, 'ok' => $ok, 'at' => $at]);
    exit;
}

if ($method !== 'GET' && $method !== 'HEAD') {
    http_response_code(405);
    header('Allow: GET, POST');
    echo json_encode(['error' => 'method not allowed']);
    exit;
}

$pages = [];

foreach ([
    'voices.json' => 'all 162 personas (voice data)',
] as $name => $note) {
    if (is_file(__DIR__ . '/' . $name)) {
        $pages[] = ['name' => $name, 'note' => $note];
    }
}

$ratings = loadRatings();
$groups = audioGroups();
$approved = 0;

foreach ($groups as $group => $files) {
    foreach ($files as $i => $file) {
        $rating = $ratings[$file['path']] ?? null;
        $isOk = is_array($rating) && ($rating['ok'] ?? false) === true;

        $groups[$group][$i]['ok'] = $isOk;
        $groups[$group][$i]['at'] = $isOk ? ($rating['at'] ?? null) : null;

        if ($isOk) {
            $approved++;
        }
    }
}

$personas = count(glob(__DIR__ . '/samples/personas/*.mp3') ?: []);

echo json_encode([
    'pages' => $pages,
    'auditions' => $groups['auditions'],
    'samples' => $groups['samples'],
    'personas' => $personas,
    'approved' => $approved,
    'ratings' => (object) $ratings,
], JSON_THROW_ON_ERROR);
