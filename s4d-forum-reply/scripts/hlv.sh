#!/usr/bin/env bash
# HLV forum thread tidy-ups. Every call changes the live site: only run after Ross says yes.
#   hlv.sh split <commentID> "<title>" [categoryID=246]  -> own thread, original poster made the author
#   hlv.sh move <commentID> <targetDiscussionID>          -> moves a reply, keeps author and format
#   hlv.sh delete <commentID>
set -euo pipefail
source <(grep VANILLA_TOKEN_FORUM ~/.bashrc)
B=https://community.spotify.com/forum/api/v2
H=(-s -A curl/8.5.0 -H "Authorization: Bearer $VANILLA_TOKEN_FORUM" -H "Content-Type: application/json")
j() { python3 -c "import json,sys;print(json.load(sys.stdin)$1)"; }
case "$1" in
split)
  c=$(curl "${H[@]}" $B/comments/$2); old=$(echo "$c" | j "['discussionID']"); uid=$(echo "$c" | j "['insertUserID']")
  body=$(python3 -c "import json,sys;print(json.dumps({'commentIDs':[int(sys.argv[1])],'newPost':{'name':sys.argv[2][:100],'categoryID':int(sys.argv[3]),'postType':'help-question','authorType':'system'}}))" "$2" "$3" "${4:-246}")
  curl "${H[@]}" -X POST $B/discussions/split -d "$body" -o /dev/null
  did=$(curl "${H[@]}" $B/comments/$2 | j "['discussionID']")
  [ "$did" = "$old" ] && { echo "SPLIT FAILED $2"; exit 1; }
  curl "${H[@]}" -X PATCH $B/discussions/$did -d "{\"insertUserID\":$uid}" -o /dev/null
  echo "$2 -> https://community.spotify.com/forum/discussion/$did (author $uid)";;
move)
  curl "${H[@]}" $B/comments/$2/edit | python3 -c "import json,sys;c=json.load(sys.stdin);print(json.dumps({'discussionID':int(sys.argv[1]),'body':c['body'],'format':c['format']}))" "$3" > /tmp/hlv-move.json
  curl "${H[@]}" -X PATCH $B/comments/$2 --data @/tmp/hlv-move.json -o /dev/null -w "move HTTP %{http_code}\n"
  curl "${H[@]}" $B/comments/$2 | python3 -c "import json,sys;c=json.load(sys.stdin);print('ok' if 'error rendering' not in c['body'] else 'BROKEN: re-save the /edit body as format wysiwyg', c['discussionID'])";;
delete) curl "${H[@]}" -X DELETE $B/comments/$2 -o /dev/null -w "delete HTTP %{http_code}\n";;
*) echo "usage: hlv.sh split|move|delete ..."; exit 1;;
esac
