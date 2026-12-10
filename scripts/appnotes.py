"""The desktop app's release notes (companion/notes/<version>.md) as HTML for the site's "App updates" page (#updates).

The same files become the GitHub release text (.github/workflows/release-notes.yml) and the short list the app shows
when an update is out, so one file per version is all there is to write. Newest version first. Each version gets
id="appv-0-5-2", so the app can link straight to it (#updates?v=0.5.2).

Only the bits of Markdown the notes use: **Heading** on its own line, "- " bullets, paragraphs, **bold**, [links](url)
and bare https:// links."""
import html, os, re


def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r'(?<![">])(https?://[^\s<]+[^\s<.,)])', r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
    return s


def md_to_html(md):
    out, para, items = [], [], []

    def flush():
        if para: out.append('<p>' + _inline(' '.join(para)) + '</p>'); para.clear()
        if items: out.append('<ul>' + ''.join('<li>' + _inline(i) + '</li>' for i in items) + '</ul>'); items.clear()

    for line in md.replace('\r', '').split('\n'):
        s = line.strip()
        head = re.fullmatch(r'\*\*(.+?)\*\*:?', s) or re.fullmatch(r'#{1,4}\s+(.+)', s)
        bullet = re.match(r'[-*]\s+(.+)', s)
        if not s: flush()
        elif head: flush(); out.append('<h4>' + _inline(head.group(1)) + '</h4>')
        elif bullet:
            if para: flush()
            items.append(bullet.group(1))
        elif items: items[-1] += ' ' + s          # a bullet that wraps onto the next line
        else: para.append(s)
    flush()
    return '\n'.join(out)


def _ver(v):
    return tuple(int(x) if x.isdigit() else 0 for x in v.split('.'))


def render(root):
    folder = os.path.join(root, 'companion', 'notes')
    vs = sorted((f[:-3] for f in os.listdir(folder) if f.endswith('.md')) if os.path.isdir(folder) else [], key=_ver, reverse=True)
    if not vs:
        return '<p class="dim">No app updates have been written up yet.</p>'
    parts = []
    for i, v in enumerate(vs):
        body = md_to_html(open(os.path.join(folder, v + '.md'), encoding='utf-8').read())
        parts.append('<section class="panel ib appv" id="appv-%s"><h3>Version %s%s</h3>%s</section>'
                     % (v.replace('.', '-'), html.escape(v), ' <span class="appnew">Latest</span>' if i == 0 else '', body))
    return '\n'.join(parts)
