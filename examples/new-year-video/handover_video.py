#!/usr/bin/env python3
"""
«Лошадь сдаёт дела Козе» — серия новогодних роликов под разные профессии одним скриптом и одним ключом.

2026 — год Лошади, 2027 — год Козы. 31 декабря, ночной офис: уставшая Лошадь передаёт Козе пропуск
и коробку с делами и даёт один «профессиональный» совет. Для каждой профессии — свой ролик.

Шаг 1 (script): LLM придумывает фразу Лошади для каждой профессии  (~$0.001)
Шаг 2 (videos): видеомодель снимает ролик по тексту (text-to-video, без картинок)
Шаг 3 (post):   локально (бесплатно) — субтитры, финальная плашка и общая нарезка (нужен ffmpeg)

Ключ берётся только из переменной окружения API_KEY (или RUAPI_API_KEY) и нигде не печатается.

  python3 handover_video.py script --jobs "программист,бухгалтер,SMM-щик,сисадмин" --out out/
  python3 handover_video.py videos --out out/ --seconds 5 --only программист   # --dry-run: только показать запрос
  python3 handover_video.py post   --out out/
"""
import argparse, json, os, shutil, subprocess, sys, time

BASE = os.environ.get("API_BASE", "https://www.ruapi.ai/v1")
_RAW_KEY = os.environ.get("API_KEY") or os.environ.get("RUAPI_API_KEY") or ""
# Ключ состоит только из латиницы, цифр и знаков: всё прочее (пробелы, перевод строки, невидимые и
# «широкие» символы из китайской/русской раскладки) при вставке попадает случайно — просто выкидываем.
KEY = "".join(c for c in _RAW_KEY if 33 <= ord(c) <= 126)
if _RAW_KEY and KEY != _RAW_KEY:
    print(f"[ключ] убрал лишние символы при вставке: {len(_RAW_KEY) - len(KEY)} шт.")
TEXT_MODEL = os.environ.get("TEXT_MODEL", "claude-haiku-5-5")
VIDEO_MODEL = os.environ.get("VIDEO_MODEL", "magi-2")
USD_PER_SECOND = float(os.environ.get("USD_PER_SECOND", "0.088"))  # magi-2 1080p, страница «Цены»; у вас может отличаться

# Одинаковое описание героев в каждом ролике — так персонажи узнаются от серии к серии.
STYLE = (
    "Пластилиновая stop-motion анимация, видны отпечатки пальцев на пластилине, тёплый мягкий свет, "
    "вертикальный кадр. Ночной офис 31 декабря: заваленный бумагами стол, на мониторе часы показывают 23:58, "
    "за окном салют, в углу маленькая ёлка с гирляндой. "
    "Уставшая коричневая Лошадь в мятом галстуке держит картонную коробку с вещами. Перед ней бодрая белая "
    "Коза с маленьким оранжевым огоньком над головой и бейджем «2027»."
)
VIDEO_PROMPT = (
    STYLE + " Лошадь протягивает Козе пропуск, смотрит ей в глаза и говорит по-русски устало и серьёзно: "
    "{{{line}}}. Коза растерянно моргает. Камера неподвижна, средний план. Тихо тикают часы, "
    "за окном хлопают салюты. Без субтитров и без надписей на экране."
)


DEFAULT_LINES = {
    "программист": "Прод не трогай. Он держится на честном слове.",
    "бухгалтер": "Годовой отчёт сдаём завтра. Ну, то есть сегодня.",
    "SMM-щик": "Охваты упали. Скажешь, что это новый алгоритм.",
    "сисадмин": "Если всё работает — ничего не трогай. Вообще ничего.",
}


def need_key():
    if not KEY:
        sys.exit("Нет ключа: read -s API_KEY && export API_KEY")


def check_key(s):
    """Бесплатная проверка ключа (GET /models) до любых платных запросов."""
    for _ in range(3):
        try:
            r = s.get(f"{BASE}/models", timeout=30)
        except Exception as e:
            print(f"[ключ] сеть ({type(e).__name__}), повторяю..."); time.sleep(5); continue
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            sys.exit(f"[ключ] сервер не принял ключ (HTTP {r.status_code}) — скопируйте ключ в консоли ещё раз")
        print(f"[ключ] HTTP {r.status_code}, повторяю..."); time.sleep(5)
    sys.exit("[ключ] не удалось проверить ключ — сеть недоступна, ничего не отправлено")


def session():
    import requests
    s = requests.Session()
    s.trust_env = os.environ.get("USE_PROXY") == "1"  # системный прокси игнорируется, USE_PROXY=1 — использовать
    s.headers.update({"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    return s


def cmd_script(a):
    need_key()
    jobs = [j.strip() for j in a.jobs.split(",") if j.strip()]
    msg = (
        "Новогодний скетч: 31 декабря Лошадь (символ 2026) сдаёт дела Козе (символ 2027) и даёт один совет "
        "по работе. Для каждой профессии придумай реплику Лошади на русском: 6–9 слов, произносится за 3–4 секунды, "
        "узнаваемая боль именно этой профессии, смешно, но без грубости, мата, политики и реальных брендов. "
        "Без кавычек и эмодзи. Ответ строго JSON: {\"профессия\": \"реплика\", ...}. Профессии: " + ", ".join(jobs)
    )
    os.makedirs(a.out, exist_ok=True)
    s = session()
    check_key(s)
    r = s.post(f"{BASE}/chat/completions", timeout=120, json={
        "model": TEXT_MODEL, "max_tokens": 1500, "messages": [{"role": "user", "content": msg}]})
    try:
        d = r.json()
    except ValueError:
        d = {"error": f"HTTP {r.status_code}: {r.text[:300]}"}
    json.dump(d, open(os.path.join(a.out, "llm_raw.json"), "w"), ensure_ascii=False, indent=2)  # для разбора
    lines, model = None, None
    try:
        if "error" in d:
            raise ValueError(d["error"])
        c = d["choices"][0]["message"].get("content") or ""
        if isinstance(c, list):  # некоторые шлюзы отдают content списком блоков
            c = "".join(x.get("text", "") for x in c if isinstance(x, dict))
        got = json.loads(c[c.find("{"): c.rfind("}") + 1])
        lines = {j: got[j] for j in jobs if isinstance(got.get(j), str)}
        model = TEXT_MODEL
        u = d.get("usage", {})
        print(f"[текст] {TEXT_MODEL}: вход {u.get('prompt_tokens')} / выход {u.get('completion_tokens')} токенов")
    except Exception as e:
        print(f"[текст] не удалось разобрать ответ LLM ({e}); ответ сохранён в {a.out}/llm_raw.json")
    if not lines:
        lines = {j: DEFAULT_LINES[j] for j in jobs if j in DEFAULT_LINES}
        print("[текст] беру готовые реплики из скрипта")
    json.dump({"lines": lines, "text_model": model}, open(os.path.join(a.out, "lines.json"), "w"),
              ensure_ascii=False, indent=2)
    for j, l in lines.items():
        print(f"  {j}: {l}")
    print(f"Можно поправить реплики руками в {a.out}/lines.json перед шагом videos.")


def cmd_videos(a):
    meta = json.load(open(os.path.join(a.out, "lines.json")))
    only = [x.strip() for x in a.only.split(",")] if a.only else None
    todo = {j: l for j, l in meta["lines"].items() if not only or j in only}
    print(f"Роликов: {len(todo)} × {a.seconds} с ≈ ${len(todo) * a.seconds * USD_PER_SECOND:.2f} (оценка по {USD_PER_SECOND}/с)")
    bodies = {j: {"model": VIDEO_MODEL, "ratio": "9:16", "duration": a.seconds,
                  "content": [{"type": "text", "text": VIDEO_PROMPT.format(line=l)}]} for j, l in todo.items()}
    if a.dry_run:
        for j, b in bodies.items():
            print(f"--- {j}\n{json.dumps(b, ensure_ascii=False, indent=2)}")
        return
    need_key()
    s = session()
    check_key(s)
    rec_path = os.path.join(a.out, "submitted.json")
    rec = json.load(open(rec_path)) if os.path.exists(rec_path) else {}
    tasks = {}
    # задачи последнего часа, которых нет в submitted.json (например, отправка оборвалась, а задача создалась)
    orphans = sorted((recent_task_ids(s, int(time.time()) - 3600) or set()) - set(rec.values()))
    for j, b in bodies.items():
        if j not in rec and orphans:
            rec[j] = orphans.pop(0); json.dump(rec, open(rec_path, "w"), ensure_ascii=False, indent=2)
            print(f"[видео] {j}: нашёл задачу последнего часа без записи, беру её вместо новой")
        if j in rec:  # уже отправляли — не платим второй раз, просто дожидаемся
            tasks[j] = rec[j]; print(f"[видео] {j}: продолжаю задачу {rec[j]}"); continue
        while len(tasks) >= 3:  # не больше 3 задач одновременно — лимит аккаунта
            poll(s, a, tasks)
        tid = submit(s, b, known=set(rec.values()))
        if not tid:
            print(f"[видео] {j}: не отправлено"); continue
        rec[j] = tid; json.dump(rec, open(rec_path, "w"), ensure_ascii=False, indent=2)
        tasks[j] = tid
        print(f"[видео] {j}: задача {tid}")
    while tasks:
        poll(s, a, tasks)


def recent_task_ids(s, since):
    """Задачи magi-2 этого ключа, созданные после since (бесплатный GET /videos)."""
    try:
        data = s.get(f"{BASE}/videos", timeout=60).json().get("data", [])
        return {t["id"] for t in data if t.get("model") == VIDEO_MODEL and t.get("created_at", 0) >= since}
    except Exception:
        return None


def submit(s, body, known):
    """Отправка с защитой от двойной оплаты: при обрыве связи сначала смотрим, не создалась ли задача."""
    for attempt in range(3):
        t0 = int(time.time()) - 5
        try:
            d = s.post(f"{BASE}/contents/generations/tasks", timeout=120, json=body).json()
            if "id" in d:
                return d["id"]
            print(f"  не принято: {d}"); return None
        except Exception as e:
            print(f"  обрыв связи при отправке ({type(e).__name__}), проверяю, создалась ли задача...")
            for _ in range(4):
                time.sleep(10)
                new = recent_task_ids(s, t0)
                if new is not None:
                    new -= known
                    if new:
                        tid = sorted(new)[0]; print(f"  задача всё-таки создана: {tid}"); return tid
                    break
            else:
                print("  не удалось проверить список задач — повторно не отправляю, чтобы не заплатить дважды")
                return None
            print("  задача не создалась, пробую ещё раз")
    return None


def poll(s, a, tasks):
    time.sleep(15)
    for j, tid in list(tasks.items()):
        try:
            t = s.get(f"{BASE}/contents/generations/tasks/{tid}", timeout=60).json()
        except Exception as e:
            print(f"[видео] {j}: сеть ({type(e).__name__}), повторю"); continue
        json.dump(t, open(os.path.join(a.out, f"task_{tid}.json"), "w"), ensure_ascii=False, indent=2)
        st = t.get("status")
        if st == "succeeded":
            v = s.get(t["content"]["video_url"], timeout=300, headers={"Authorization": ""})
            fn = os.path.join(a.out, f"raw_{j}.mp4")
            open(fn, "wb").write(v.content)
            print(f"[видео] {j}: готово -> {fn} ({len(v.content) // 1024} КБ)")
            tasks.pop(j)
        elif st in ("failed", "cancelled", "expired"):
            print(f"[видео] {j}: {st} {t.get('error')}")
            tasks.pop(j)
        else:
            print(f"[видео] {j}: {st}")


# ---------- шаг 3: локальный монтаж (без API) ----------

def ffmpeg_bin():
    f = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not f:
        try:
            import imageio_ffmpeg
            f = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            sys.exit("Нужен ffmpeg: brew install ffmpeg  (или pip install imageio-ffmpeg)")
    return f


def font(size):
    from PIL import ImageFont
    for p in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, f, width):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            out.append(cur); cur = w
    return out + [cur]


def caption_png(text, path, W, H, title=None):
    """Прозрачная плашка: подпись профессии сверху и реплика снизу (читается и без звука)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if title:
        f = font(int(W * 0.055))
        tw = d.textlength(title, font=f)
        x, y = (W - tw) / 2, H * 0.06
        d.rounded_rectangle([x - 30, y - 18, x + tw + 30, y + f.size + 24], 24, fill=(255, 255, 255, 230))
        d.text((x, y), title, font=f, fill=(20, 20, 20, 255))
    f = font(int(W * 0.05))
    lines = wrap(d, text, f, W * 0.84)
    y = H * 0.78
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill="white", stroke_width=6, stroke_fill="black")
        y += f.size * 1.25
    im.save(path)


def plural(n):
    return "ролик" if n % 10 == 1 and n % 100 != 11 else ("ролика" if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else "роликов")


def endcard_png(path, W, H, n, text_model=None):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (18, 18, 24))
    d = ImageDraw.Draw(im)
    rows = [("С Новым 2027 годом!", 0.075, (255, 255, 255)),
            ("", 0.03, None),
            (f"{n} {plural(n)} — один скрипт на Python", 0.042, (230, 230, 230)),
            (f"реплики: {text_model}" if text_model else "", 0.036, (170, 200, 255)),
            (f"видео: {VIDEO_MODEL}", 0.036, (170, 200, 255)),
            ("", 0.03, None),
            ("один API-ключ RuAPI", 0.045, (255, 200, 90)),
            ("код — на GitHub: ruapi-examples", 0.034, (200, 200, 200))]
    y = H * 0.30
    for t, s, c in rows:
        f = font(int(W * s))
        if t:
            d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)
        y += f.size * 1.6
    im.save(path)


def probe(ff, path):
    r = subprocess.run([ff, "-i", path], capture_output=True, text=True).stderr
    import re
    m = re.search(r", (\d{3,4})x(\d{3,4})", r)
    return (int(m.group(1)), int(m.group(2))) if m else (1080, 1920)


def cmd_post(a):
    ff = ffmpeg_bin()
    meta = json.load(open(os.path.join(a.out, "lines.json")))
    parts = []
    for j, line in meta["lines"].items():
        raw = os.path.join(a.out, f"raw_{j}.mp4")
        if not os.path.exists(raw):
            continue
        W, H = probe(ff, raw)
        cap = os.path.join(a.out, f"cap_{j}.png")
        caption_png(line, cap, W, H, title=j[:1].upper() + j[1:])
        dst = os.path.join(a.out, f"final_{j}.mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", raw, "-i", cap, "-filter_complex",
                        f"[0:v]scale={W}:{H},setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p[o]", "-map", "[o]",
                        "-map", "0:a?", "-r", "25", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-ar", "44100",
                        "-ac", "2", dst], check=True)
        parts.append((dst, W, H))
        print(f"[монтаж] {dst}")
    if not parts:
        sys.exit("Нет raw_*.mp4 — сначала шаг videos")
    W, H = parts[0][1], parts[0][2]
    end_png = os.path.join(a.out, "endcard.png")
    endcard_png(end_png, W, H, len(parts), meta.get("text_model"))
    end = os.path.join(a.out, "endcard.mp4")
    subprocess.run([ff, "-y", "-loglevel", "error", "-loop", "1", "-t", "2.5", "-i", end_png, "-f", "lavfi", "-t", "2.5",
                    "-i", "anullsrc=r=44100:cl=stereo", "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", end], check=True)
    files = [p[0] for p in parts] + [end]
    inputs = sum([["-i", f] for f in files], [])
    fc = "".join(f"[{i}:v][{i}:a]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]"
    out = os.path.join(a.out, "handover_all.mp4")
    subprocess.run([ff, "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "20", "-c:a", "aac", out], check=True)
    print(f"[монтаж] общая нарезка -> {out}")


p = argparse.ArgumentParser()
sp = p.add_subparsers(dest="cmd", required=True)
c = sp.add_parser("script"); c.add_argument("--jobs", required=True); c.add_argument("--out", default="out")
v = sp.add_parser("videos"); v.add_argument("--out", default="out"); v.add_argument("--seconds", type=int, default=5)
v.add_argument("--only", default=""); v.add_argument("--dry-run", action="store_true")
o = sp.add_parser("post"); o.add_argument("--out", default="out")
a = p.parse_args()
{"script": cmd_script, "videos": cmd_videos, "post": cmd_post}[a.cmd](a)
