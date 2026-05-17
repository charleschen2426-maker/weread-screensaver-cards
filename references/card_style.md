# Card Style Reference

## Intent

Create images that work as desktop screensavers, not ordinary social cards. The viewer should be able to glance at the screen and reconnect with one strong thought from a previous reading moment.

## Layout

- Canvas: 16:9 landscape, preferably 2560x1440 or similar.
- Focal area: the user's thought summary, usually centered or slightly off-center, occupying the strongest visual position without becoming a generic title.
- Metadata: book title, author, likes, and short quote sit at low visual priority near an edge or in a quiet side area.
- Do not use a large title such as "Knowledge Card" or "Reading Note".
- Do not place multiple note cards on one canvas.
- Keep wide safe margins so the image works behind macOS time, widgets, lock-screen controls, and desktop icons.

## Visual Direction

- Calm, premium, high-design wallpaper.
- Use generous whitespace and disciplined typography.
- Prefer subtle symbolic imagery that matches the idea: horizon, archive, signal, map, window, path, light, paper texture, data field, architectural space.
- Use restrained contrast and a small number of accent colors.
- Avoid busy illustrations, stock-photo cliches, obvious AI glow, bokeh blobs, fake app dashboards, decorative charts, QR codes, watermarks, logos, phone mockups, UI chrome, or social-media poster aesthetics.

## Text Hierarchy

1. Thought summary: largest and clearest text.
2. Quoted original text: smaller, short, can be truncated.
3. Book title and author: small metadata.
4. Likes: small numeric marker, not a badge-heavy social UI element.

## Composition Quality Bar

- The card should feel like a finished desktop wallpaper, not a screenshot of a card component.
- The text block should be integrated into the scene with enough quiet space around it.
- The thought summary may be broken into 2-4 balanced lines if needed.
- For long thoughts, reduce type size and use 4-6 balanced lines rather than shrinking the whole design or crowding metadata.
- Metadata should be readable but should not compete with the summary.
- Do not invent extra slogans, headings, captions, dates, or decorative labels.

## Prompt Skeleton

Use this structure for single-note GPT Image prompts:

```text
Create exactly one 16:9 landscape desktop screensaver wallpaper, not a collage, not a grid, not a mockup, not a social media poster.

Design direction:
quiet premium editorial wallpaper, refined Chinese typography, spacious composition, subtle symbolic background, cinematic but restrained lighting, high design quality. Use wide safe margins. Avoid busy illustration, app UI, charts, icons, QR codes, logos, watermarks, frames, rounded card containers, and decorative badges.

Text hierarchy:
The user's thought summary is the visual focus. Do not add a big generic title. Do not add any text not listed below. Do not translate or rewrite the Chinese.
If the thought is long, use smaller elegant type and 4-6 balanced lines; if it is short, give it stronger quiet presence with 1-3 lines.

Focal thought summary:
「{thought_summary}」

Secondary metadata, small and low priority:
Book: {book_title}
Author: {author}
Likes: {likes}
Original quote excerpt: 「{quote_excerpt}」

Make it suitable for macOS desktop wallpaper and screensaver rotation. The final image should feel calm, thoughtful, and premium when viewed full screen.
```

If text fidelity is critical, change the instruction to reserve empty text areas and overlay exact text locally.
