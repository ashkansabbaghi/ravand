#!/usr/bin/env bash
# ravand prerequisite check: one line per check, "OK <check>", "WARN <check>: <fix>" or
# "FAIL <check>: <fix>". Exits 1 when any check fails. The ClickUp connector is checked by
# the ravand-doctor skill itself, since only a Claude session can call it.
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
  user=$(GITLAB_HOST=$HOST glab api user 2>/dev/null | json_field username)
  if [ -n "$user" ]; then
    ok "gitlab user $user"
  else
    fail "gitlab user" "run: glab auth login --hostname $HOST"
  fi
  scopes=$(GITLAB_HOST=$HOST glab api personal_access_tokens/self 2>/dev/null | json_field scopes)
  case ",$scopes," in
    *,api,*) ok "gitlab token scopes $scopes" ;;
    ,,) warn "gitlab token scopes" "could not read the token; approve and MR comments may fail with 401/403" ;;
    *) warn "gitlab token scopes $scopes" "approve and MR comment rights cannot be confirmed from these scopes; if review-mr gets 403, make a token with the api scope (or MR write permissions) and run: glab auth login --hostname $HOST" ;;
  esac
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
