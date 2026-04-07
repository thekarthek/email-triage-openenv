#!/usr/bin/env bash
# Pre-submission validation script (adapted from competition requirements)

set -e

BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_BUILD_TIMEOUT=300

log() {
  echo -e "${BOLD}$1${NC}"
}

pass() {
  echo -e "${GREEN}✓ $1${NC}"
}

fail() {
  echo -e "${RED}✗ $1${NC}"
}

hint() {
  echo -e "  ${BOLD}→${NC} $1"
}

stop_at() {
  echo ""
  echo -e "${RED}${BOLD}Validation failed at $1${NC}"
  exit 1
}

run_with_timeout() {
  local timeout=$1
  shift
  timeout "$timeout" "$@" || return 1
}

# ============================================================================
# VALIDATION STEPS
# ============================================================================

clear
echo ""
echo "${BOLD}========================================${NC}"
echo "${BOLD}Email Triage OpenEnv - Validation${NC}"
echo "${BOLD}========================================${NC}"
echo ""

log "${BOLD}Step 1/4: Checking project structure${NC} ..."

# Check for required files
REQUIRED_FILES=("openenv.yaml" "environment.py" "inference.py" "Dockerfile" "requirements.txt" "README.md")

for file in "${REQUIRED_FILES[@]}"; do
  if [ -f "$REPO_DIR/$file" ]; then
    pass "Found $file"
  else
    fail "Missing $file"
    stop_at "Step 1"
  fi
done

log ""
log "${BOLD}Step 2/4: Running docker build${NC} ..."

if ! command -v docker &>/dev/null; then
  fail "docker command not found"
  hint "Install Docker: https://docs.docker.com/get-docker/"
  stop_at "Step 2"
fi

BUILD_OK=false
BUILD_OUTPUT=$(run_with_timeout "$DOCKER_BUILD_TIMEOUT" docker build "$REPO_DIR" 2>&1) && BUILD_OK=true

if [ "$BUILD_OK" = true ]; then
  pass "Docker build succeeded"
else
  fail "Docker build failed (timeout=${DOCKER_BUILD_TIMEOUT}s)"
  printf "%s\n" "$BUILD_OUTPUT" | tail -20
  stop_at "Step 2"
fi

log ""
log "${BOLD}Step 3/4: Validating openenv.yaml${NC} ..."

# Check YAML structure
if python3 -c "
import yaml
try:
    with open('$REPO_DIR/openenv.yaml', 'r') as f:
        data = yaml.safe_load(f)
    assert 'name' in data, 'Missing name field'
    assert 'tasks' in data, 'Missing tasks field'
    assert len(data['tasks']) >= 3, 'Must have at least 3 tasks'
    print('✓ YAML structure valid')
except Exception as e:
    print(f'✗ YAML validation failed: {e}')
    exit(1)
" 2>/dev/null; then
  pass "openenv.yaml is valid"
else
  fail "openenv.yaml validation failed"
  hint "Please fix YAML syntax errors"
  stop_at "Step 3"
fi

log ""
log "${BOLD}Step 4/4: Testing environment import${NC} ..."

# Test Python imports
if python3 -c "
import sys
sys.path.insert(0, '$REPO_DIR')
from environment import EmailTriageEnv, EmailTriageObservation, EmailTriageAction
print('✓ All imports successful')

# Quick environment test
env = EmailTriageEnv('basic_triage')
obs = env.reset()
print(f'✓ Environment reset successful')
print(f'✓ Initial observation: email_id={obs.current_email.id}, task={obs.task_type}')
" 2>/dev/null; then
  pass "Environment imports and initializes correctly"
else
  fail "Environment test failed"
  hint "Check environment.py for syntax errors"
  stop_at "Step 4"
fi

log ""
log ""
printf "${BOLD}========================================${NC}\n"
printf "${GREEN}${BOLD}  All 4/4 checks passed!${NC}\n"
printf "${GREEN}${BOLD}  Your submission is ready to submit.${NC}\n"
printf "${BOLD}========================================${NC}\n"
printf "\n"

echo "Next steps:"
echo "  1. Set up .env file with API credentials"
echo "  2. Run: python inference.py"
echo "  3. Push to Hugging Face Spaces"
echo ""

exit 0
