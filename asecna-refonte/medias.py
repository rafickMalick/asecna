"""Images et polices de build.py.

Le HTML porte un jeton §clé§ à la place de chaque média. À la fin du build :
- dist/index.html reçoit une donnée intégrée (data:), en une seule taille ;
- dist/web/ reçoit des fichiers media/<empreinte>.<ext>, en plusieurs tailles (srcset) pour les photos.
Les encodages sont mis en cache dans .cache/ : un second build est presque instantané.

Dépendances : Pillow et numpy (photos, détourage), fontTools et brotli (polices allégées).
Sans elles, le build marche encore, avec des fichiers plus lourds (voir HANDOFF.md)."""
import base64, hashlib, io, math, os, re
try:
    from PIL import Image, ImageDraw, ImageOps
    import numpy as np
except ImportError:
    Image = None
try:
    from fontTools import subset as fsub
    from fontTools.ttLib import TTFont
    import brotli  # noqa: F401  (nécessaire à l'écriture du woff2)
except ImportError:
    fsub = None

CACHE = '.cache'
VERSION = 'v2'  # changer pour forcer un nouvel encodage de tous les médias
GIF = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=='
M = {}  # clé -> description du média
TEXT = ['']  # texte de la page, pour ne garder que les caractères utiles des polices


def _sha(b):
    return hashlib.sha1(b).hexdigest()


def _sig(path):
    return _sha(open(path, 'rb').read())


def tok(k):
    return f'§{k}§'


# ---------- enregistrement ----------

def photo(k, path, web=(480, 800, 1200, 1600), one=1200, q=72):
    """Photo : WebP, plusieurs largeurs pour le web, une seule pour le fichier unique."""
    if not Image:
        return raw(k, path)
    M[k] = dict(kind='img', sig=_sig(path), load=lambda: ImageOps.exif_transpose(Image.open(path)), web=web, one=one, q=q)
    return tok(k)


def image(k, load, sig, web, one, q=78):
    """Image calculée (détourage) : load() rend une image PIL."""
    M[k] = dict(kind='img', sig=sig, load=load, web=web, one=one, q=q)
    return tok(k)


def icon(k, path, side=128):
    """Petite image carrée (logo) : réduite, WebP."""
    if not Image:
        return raw(k, path)
    M[k] = dict(kind='img', sig=_sig(path) + str(side), load=lambda: _fit(Image.open(path), side), web=(side,), one=side, q=90)
    return tok(k)


def raw(k, path, mime=None):
    """Fichier gardé tel quel (images 3D déjà en WebP)."""
    ext = path.rsplit('.', 1)[1].lower()
    M[k] = dict(kind='raw', path=path, mime=mime or {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg'}.get(ext, f'image/{ext}'), ext={'jpeg': 'jpg'}.get(ext, ext))
    return tok(k)


def font(k, path, axes=None):
    """Police woff2, réduite aux caractères de la page et aux plages d'axes utiles (axes={'wght': (600, 850)}),
    si fontTools est présent."""
    M[k] = dict(kind='font', path=path, mime='font/woff2', ext='woff2', axes=axes or {})
    return tok(k)


def _fit(im, side):
    im = im.convert('RGBA')
    im.thumbnail((side, side), Image.LANCZOS)
    return im


# ---------- encodage ----------

def _widths(e, W):
    ws = [w for w in e['web'] if w < W * .9] + [min(W, max(e['web']))]
    return sorted(set(ws))


def _im(e):
    if '_im' not in e:
        e['_im'] = e['load']()
    return e['_im']


def _enc(e, w):
    """Image e en WebP, largeur w au plus. Résultat mis en cache sur disque."""
    sig = f"{VERSION}|{e['sig']}|{w}|{e['q']}"
    f = f'{CACHE}/{_sha(sig.encode())[:24]}.webp'
    if os.path.exists(f):
        return open(f, 'rb').read()
    im = _im(e)
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGBA' if 'transparency' in im.info or 'A' in im.getbands() else 'RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=e['q'], method=6)
    os.makedirs(CACHE, exist_ok=True)
    open(f, 'wb').write(b.getvalue())
    return b.getvalue()


def _size(e):
    if 'W' not in e:
        e['W'] = _im(e).width
    return e['W']


def _font(e):
    d = open(e['path'], 'rb').read()
    if not fsub:
        return d
    chars = set(TEXT[0]) | {chr(c) for c in [*range(0x20, 0x7F), *range(0xA0, 0x100), 0x152, 0x153, 0x178, 0x2010, 0x2011,
                                              0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x202F, 0x2009,
                                              0x20AC, 0x2192, 0x2190, 0x2212, 0x2715]}
    chars = ''.join(sorted(c for c in chars if c.isprintable() or c in '   '))
    sig = f"{VERSION}|{_sha(d)}|{chars}|{sorted(e['axes'].items())}"
    f = f'{CACHE}/{_sha(sig.encode())[:24]}.woff2'
    if os.path.exists(f):
        return open(f, 'rb').read()
    o = fsub.Options()
    o.flavor = 'woff2'
    o.layout_features = ['*']
    o.name_IDs = ['*']
    o.notdef_outline = True
    t = TTFont(io.BytesIO(d))
    if e['axes'] and 'fvar' in t:
        from fontTools.varLib import instancer
        t = instancer.instantiateVariableFont(t, e['axes'], updateFontNames=False)
    s = fsub.Subsetter(o)
    s.populate(text=chars)
    s.subset(t)
    b = io.BytesIO()
    t.flavor = 'woff2'
    t.save(b)
    os.makedirs(CACHE, exist_ok=True)
    open(f, 'wb').write(b.getvalue())
    return b.getvalue()


def _one(k):
    """Version unique d'un média : (octets, type mime, extension)."""
    e = M[k]
    if e['kind'] == 'img':
        return _enc(e, min(_size(e), e['one'])), 'image/webp', 'webp'
    if e['kind'] == 'font':
        return _font(e), e['mime'], e['ext']
    return open(e['path'], 'rb').read(), e['mime'], e['ext']


# ---------- rendu ----------

TOKEN = re.compile(r'§([A-Za-z0-9_-]+)§')


def single(html, drop=()):
    """Fichier unique : chaque jeton devient une donnée intégrée. Les clés de drop deviennent une image vide."""
    def r(m):
        k = m.group(1)
        if k in drop:
            return GIF
        d, mime, _ = _one(k)
        return f'data:{mime};base64,' + base64.b64encode(d).decode()
    return TOKEN.sub(r, html)


def web(html, out):
    """Version à héberger : écrit les fichiers dans out/media et rend le HTML qui les appelle."""
    os.makedirs(f'{out}/media', exist_ok=True)
    seen = {}

    def put(d, ext):
        n = f'media/{_sha(d)[:12]}.{ext}'
        if n not in seen:
            open(f'{out}/{n}', 'wb').write(d)
            seen[n] = len(d)
        return n

    def file(k, w=None):
        e = M[k]
        if e['kind'] == 'img':
            return put(_enc(e, w or min(_size(e), max(e['web']))), 'webp')
        d, _, ext = _one(k)
        return put(d, ext)

    def tag(m):
        t = m.group(0)
        k = re.search(r'src="§([A-Za-z0-9_-]+)§"', t).group(1)
        e = M[k]
        if e['kind'] != 'img':
            return t.replace(f'src="§{k}§"', f'src="{file(k)}"')
        ws = _widths(e, _size(e))
        src = file(k, min(ws, key=lambda w: abs(w - 800)))
        if len(ws) > 1:
            t = t.replace(f'src="§{k}§"', f'src="{src}" srcset="' + ', '.join(f'{file(k, w)} {w}w' for w in ws) + '"')
            if ' sizes=' not in t:
                t = t.replace('<img ', '<img sizes="100vw" ', 1)
        else:
            t = t.replace(f'src="§{k}§"', f'src="{src}"')
        return t

    html = re.sub(r'<img\b[^>]*\bsrc="§[A-Za-z0-9_-]+§"[^>]*>', tag, html)
    html = TOKEN.sub(lambda m: file(m.group(1)), html)
    return html, seen


def report():
    """Poids de chaque famille de médias en version unique, pour le bilan."""
    return {k: len(_one(k)[0]) for k in M}


# ---------- détourage de la tour et de l'avion ----------
# Reproduit à l'identique les anciens filtres SVG (#ky, #kp, #rw) et leurs clip-path, une fois pour toutes :
# le navigateur n'a plus de filtre à recalculer pendant les animations. Coordonnées en % de la photo.

TOUR_HAUT = [(18, 4), (76, 4), (76, 35), (66, 47.5), (57.5, 53), (38, 53), (32, 47.5), (18, 35)]  # cabine, ciel retiré
TOUR_FUT = [(38.4, 52.6), (56.4, 52.6), (56.7, 96), (38.4, 96)]  # fût, gardé entier
AV_CORPS = [(0, 20), (100, 20), (100, 59), (66, 59), (65.4, 62.4), (56, 62.4), (54, 65), (44, 65), (32, 57), (0, 51)]
AV_MARQUES = [[(64.9, 42.8), (89.3, 42), (89.3, 45), (95.9, 45), (95.9, 48.8), (93.7, 48.8), (93.7, 45.1), (89.3, 45.1), (89.3, 48.6), (64.9, 48.6)],
              [(21.9, 46.1), (29.5, 46.1), (29.5, 49.9), (21.9, 49.9)]]  # marques d'origine, repeintes en blanc


def box(polys, W, H):
    """Rectangle qui contient les polygones, en pixels."""
    xs = [x for p in polys for x, _ in p]
    ys = [y for p in polys for _, y in p]
    return (max(0, math.floor(min(xs) / 100 * W)), max(0, math.floor(min(ys) / 100 * H)),
            min(W, math.ceil(max(xs) / 100 * W)), min(H, math.ceil(max(ys) / 100 * H)))


def place(b, W, H):
    """Position CSS d'une image recadrée sur b, dans un cadre de la taille de la photo d'origine."""
    return f'left:{b[0] / W * 100:.3f}%;top:{b[1] / H * 100:.3f}%;width:{(b[2] - b[0]) / W * 100:.3f}%;height:{(b[3] - b[1]) / H * 100:.3f}%'


def _mask(polys, W, H, ss=3):
    m = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([(x / 100 * W * ss, y / 100 * H * ss) for x, y in p], fill=255)
    return np.asarray(m.resize((W, H), Image.BOX), np.float32) / 255


def _key(a, k, c):
    """Alpha d'un détourage par teinte : k*(rouge - bleu) + c, borné à [0, 1]. Le ciel bleu devient transparent."""
    return np.clip(k * (a[..., 0] - a[..., 2]) + c, 0, 1)


def _rgba(rgb, A):
    return Image.fromarray(np.dstack([np.uint8(np.clip(rgb, 0, 1) * 255 + .5), np.uint8(A * 255 + .5)]), 'RGBA')


def tower(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    a = np.asarray(im, np.float32) / 255
    A = 1 - (1 - _mask([TOUR_FUT], W, H)) * (1 - _key(a, 14, 2.3) * _mask([TOUR_HAUT], W, H))
    return _rgba(a, A).crop(box([TOUR_HAUT, TOUR_FUT], W, H))


def _table(v, tv):
    tv = np.array(tv, np.float32)
    n = len(tv) - 1
    x = np.clip(v, 0, 1) * n
    k = np.minimum(x.astype(int), n - 1)
    return tv[k] + (x - k) * (tv[k + 1] - tv[k])


def plane(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    a = np.asarray(im, np.float32) / 255
    r = a[..., 0]
    blanc = np.dstack([_table(r, [0, .2, .4, .62, .88, .95, .96])] * 2 + [_table(np.minimum(r + .01, 1), [0, .2, .4, .62, .88, .95, .97])])
    Ac = _key(a, 12, 3.1) * _mask([AV_CORPS], W, H)
    Am = _mask(AV_MARQUES, W, H)
    A = Am + Ac * (1 - Am)
    C = (blanc * Am[..., None] + a * (Ac * (1 - Am))[..., None]) / np.maximum(A, 1e-6)[..., None]
    return _rgba(C, A).crop(box([AV_CORPS], W, H))
