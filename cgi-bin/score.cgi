#!/bin/sh
DATA=/etc/site-data; SCORES="$DATA/scores.txt"; SESS="$DATA/sessions.txt"; touch "$SCORES" "$SESS"
BODY=$(dd bs=1 count="${CONTENT_LENGTH:-0}" 2>/dev/null)
SCORE=$(printf '%s' "$BODY" | sed -n 's/.*score=\([0-9]*\).*/\1/p')
TOKEN=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*sess=\([a-f0-9]*\).*/\1/p')
WHO=$(sed -n "s/^$TOKEN://p" "$SESS" | head -1)
if [ -n "$WHO" ] && [ -n "$SCORE" ]; then
  OLD=$(sed -n "s/^$WHO://p" "$SCORES" | head -1); OLD=${OLD:-0}
  if [ "$SCORE" -gt "$OLD" ]; then grep -v "^$WHO:" "$SCORES" > "$SCORES.tmp"; echo "$WHO:$SCORE" >> "$SCORES.tmp"; mv "$SCORES.tmp" "$SCORES"; fi
fi
printf 'Content-Type: text/plain\r\n\r\nok'
