#!/usr/bin/env bash
# ravand prerequisite check: one line per check, "OK <check>", "WARN <check>: <fix>" or
# "FAIL <check>: <fix>". Exits 1 when any check fails. The ClickUp connector is checked by
# the ravand-doctor skill itself, since only a Claude session can call it.
# Usage: doctor.sh [project/path]   (default: the GitLab project of the current checkout)
HOST=git.services.iranpage.net
status=0
ok() { echo "OK $1"; }
warn() { echo "WARN $1: $2"; }
fail() { echo "FAIL $1: $2"; status=1; }
json_field() { python3 -c "import sys,json
try: d=json.load(sys.stdin)
except Exception: d={}
v=d.get('$1','') if isinstance(d,dict) else ''
print(','.join(v) if isinstance(v,list) else v)" 2>/dev/null; }

if command -v glab >/dev/null 2>&1; then
  ok "glab"
  me=$(GITLAB_HOST=$HOST glab api user 2>/dev/null)
  user=$(printf '%s' "$me" | json_field username)
  user_id=$(printf '%s' "$me" | json_field id)
  if [ -n "$user" ]; then
    ok "gitlab user $user"
  else
    fail "gitlab user" "run: glab auth login --hostname $HOST"
  fi
  scopes=$(GITLAB_HOST=$HOST glab api personal_access_tokens/self 2>/dev/null | json_field scopes)
  case ",$scopes," in
    *,api,*) ok "gitlab token scopes $scopes (the project role is checked below)" ;;
    ,,) warn "gitlab token scopes" "could not read the token; approve and MR comments may fail with 401/403" ;;
    *) warn "gitlab token scopes $scopes" "approve and MR comment rights cannot be confirmed from these scopes; if review-mr gets 403, make a token with the api scope (or MR write permissions) and run: glab auth login --hostname $HOST" ;;
  esac
  project=${1:-$(git remote get-url origin 2>/dev/null | python3 -c 'import re, sys; m = re.search(r"iranpage\.net[:/](.+?)(?:\.git)?$", sys.stdin.read().strip()); print(m.group(1) if m else "")')}
  if [ -z "$project" ]; then
    warn "gitlab role" "no project given; run doctor.sh <group/project> (or from a checkout) to check you can approve there"
  elif [ -n "$user_id" ]; then
    encoded=$(python3 -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$project")
    level=$(GITLAB_HOST=$HOST glab api "projects/$encoded/members/all/$user_id" 2>/dev/null | json_field access_level)
    if [ -z "$level" ]; then
      warn "gitlab role in $project" "could not read your membership; approve and MR comments may fail with 403"
    elif [ "$level" -ge 30 ]; then
      ok "gitlab role $level in $project"
    else
      warn "gitlab role $level in $project" "approving needs Developer (30) or higher; ask a maintainer of the project"
    fi
  fi
else
  fail "glab" "install the glab CLI, then run: glab auth login --hostname $HOST"
fi

if command -v python3 >/dev/null 2>&1; then
  version=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
  if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    ok "python3 $version"
  else
    fail "python3 $version" "install Python 3.10 or newer"
  fi
else
  fail "python3" "install Python 3.10 or newer"
fi

checker=$(find "$HOME/.claude/plugins" -path '*persian-voice*' -name check_persian.py -print -quit 2>/dev/null)
if [ -n "$checker" ]; then
  ok "persian-voice checker"
else
  warn "persian-voice checker" "optional: install the persian-voice plugin from the Organization library to check Persian drafts"
fi

exit $status
