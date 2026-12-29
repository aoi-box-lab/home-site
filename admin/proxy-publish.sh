#!/bin/sh
URL=$(cat /etc/tunnel-url.txt 2>/dev/null)
[ -n "$URL" ] || exit 0
[ "$URL" = "$(cat /etc/.published-url 2>/dev/null)" ] && exit 0
TOKEN=$(cat /etc/gh-token 2>/dev/null)
[ -n "$TOKEN" ] || exit 0
B64=$(printf '%s\n' "$URL" | awk 'BEGIN{chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";for(i=0;i<256;i++)ord[sprintf("%c",i)]=i}{s=s $0 "\n"}END{n=length(s);out="";for(i=1;i<=n;i+=3){a=ord[substr(s,i,1)];b=(i+1<=n)?ord[substr(s,i+1,1)]:0;c=(i+2<=n)?ord[substr(s,i+2,1)]:0;out=out substr(chars,int(a/4)+1,1) substr(chars,(a%4)*16+int(b/16)+1,1);out=out ((i+1<=n)?substr(chars,(b%16)*4+int(c/64)+1,1):"=");out=out ((i+2<=n)?substr(chars,c%64+1,1):"=")}print out}')
OK=1
for REPO in yamabiko-proxy-config home-site; do
API="https://api.github.com/repos/aoi-box-lab/$REPO/contents/tunnel-url.txt"
SHA=$(curl -s -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" "$API" | sed -n 's/.*"sha": *"\([0-9a-f]*\)".*/\1/p' | head -1)
if [ -n "$SHA" ]; then BODY="{\"message\":\"Update tunnel URL\",\"content\":\"$B64\",\"sha\":\"$SHA\"}"; else BODY="{\"message\":\"Update tunnel URL\",\"content\":\"$B64\"}"; fi
CODE=$(curl -s -o /tmp/publish-resp.json -w '%{http_code}' -X PUT -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" -d "$BODY" "$API")
[ "$CODE" = "200" ] || [ "$CODE" = "201" ] || OK=0
done
[ "$OK" = "1" ] && printf '%s' "$URL" > /etc/.published-url
