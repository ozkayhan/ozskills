#!/usr/bin/env bash
set -o pipefail

# ═══════════════════════════════════════════════════════════════════════════
# Colors & Styling
# ═══════════════════════════════════════════════════════════════════════════
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly CYAN='\033[0;36m'
readonly BOLD='\033[1m'
readonly NC='\033[0m' # No Color

readonly ICON_SUCCESS='✓'
readonly ICON_ERROR='✗'
readonly ICON_SKIP='⊘'
readonly ICON_WARN='⚠'
readonly ICON_INFO='ℹ'

# ═══════════════════════════════════════════════════════════════════════════
# Logging & Counters
# ═══════════════════════════════════════════════════════════════════════════
COPIED=0
UPDATED=0
SKIPPED=0
FAILED=0
START_TIME=$(date +%s)
LOG_FILE="/tmp/sync-gemini-skills-$(date +%Y%m%d-%H%M%S).log"

log() {
  local level=$1
  shift
  local msg="$@"
  local timestamp=$(date '+%H:%M:%S')

  case "$level" in
    "INFO")
      echo -e "${CYAN}${ICON_INFO}${NC} ${BLUE}[$timestamp]${NC} $msg" | tee -a "$LOG_FILE"
      ;;
    "SUCCESS")
      echo -e "${GREEN}${ICON_SUCCESS}${NC} ${BLUE}[$timestamp]${NC} ${GREEN}$msg${NC}" | tee -a "$LOG_FILE"
      ;;
    "ERROR")
      echo -e "${RED}${ICON_ERROR}${NC} ${BLUE}[$timestamp]${NC} ${RED}$msg${NC}" | tee -a "$LOG_FILE"
      ;;
    "WARN")
      echo -e "${YELLOW}${ICON_WARN}${NC} ${BLUE}[$timestamp]${NC} ${YELLOW}$msg${NC}" | tee -a "$LOG_FILE"
      ;;
    "SKIP")
      echo -e "${YELLOW}${ICON_SKIP}${NC} ${BLUE}[$timestamp]${NC} ${YELLOW}$msg${NC}" | tee -a "$LOG_FILE"
      ;;
  esac
}

progress_bar() {
  local current=$1
  local total=$2
  local width=30
  local percent=$((current * 100 / total))
  local filled=$((percent * width / 100))

  printf "\r${CYAN}[${NC}"
  printf '%*s' "$filled" | tr ' ' '█'
  printf '%*s' "$((width - filled))" | tr ' ' '░'
  printf "${CYAN}]${NC} %3d%% (%d/%d)${NC}" "$percent" "$current" "$total"
}

# ═══════════════════════════════════════════════════════════════════════════
# Utility Functions
# ═══════════════════════════════════════════════════════════════════════════
check_prerequisites() {
  log "INFO" "Ön koşullar kontrol ediliyor..."

  # Check source exists
  if [ ! -d "$SRC" ]; then
    log "ERROR" "Kaynak dizin bulunamadı: $SRC"
    return 1
  fi

  # Count skills
  local skill_count=$(find "$SRC" -maxdepth 1 -type d ! -name "skills" | wc -l)
  if [ "$skill_count" -eq 0 ]; then
    log "WARN" "Hiç skill bulunamadı: $SRC"
    return 1
  fi

  log "SUCCESS" "Ön koşullar tamam ($skill_count skill bulundu)"
  return 0
}

create_destination() {
  log "INFO" "Hedef dizin hazırlanıyor: $DST"

  if [ -d "$DST" ]; then
    log "INFO" "Hedef dizin zaten var"
  else
    if mkdir -p "$DST" 2>/dev/null; then
      log "SUCCESS" "Hedef dizin oluşturuldu"
    else
      log "ERROR" "Hedef dizin oluşturulamadı (izin sorunu?): $DST"
      return 1
    fi
  fi

  # Check write permissions
  if [ ! -w "$DST" ]; then
    log "ERROR" "Hedef dizine yazma izni yok: $DST"
    return 1
  fi

  return 0
}

sync_skill() {
  local skill_path=$1
  local skill_name=$(basename "$skill_path")
  local dest_path="$DST/$skill_name"

  # Validate skill structure
  if [ ! -f "$skill_path/SKILL.md" ]; then
    log "WARN" "SKILL.md bulunamadı: $skill_name"
    ((FAILED++))
    return 1
  fi

  # Handle existing skill
  if [ -d "$dest_path" ]; then
    local src_mtime=$(stat -f %m "$skill_path" 2>/dev/null || echo 0)
    local dst_mtime=$(stat -f %m "$dest_path" 2>/dev/null || echo 0)

    if [ "$src_mtime" -gt "$dst_mtime" ]; then
      if rm -rf "$dest_path" 2>/dev/null && cp -r "$skill_path" "$dest_path" 2>/dev/null; then
        log "SUCCESS" "Güncellendi: $skill_name"
        ((UPDATED++))
        return 0
      else
        log "ERROR" "Güncellenirken hata: $skill_name"
        ((FAILED++))
        return 1
      fi
    else
      log "SKIP" "Zaten güncel: $skill_name"
      ((SKIPPED++))
      return 0
    fi
  fi

  # Copy new skill
  if cp -r "$skill_path" "$dest_path" 2>/dev/null; then
    log "SUCCESS" "Kopyalandı: $skill_name"
    ((COPIED++))
    return 0
  else
    log "ERROR" "Kopyalanırken hata: $skill_name"
    ((FAILED++))
    return 1
  fi
}

print_summary() {
  local elapsed=$(($(date +%s) - START_TIME))
  local total=$((COPIED + UPDATED + SKIPPED + FAILED))

  echo ""
  echo -e "${BOLD}════════════════════════════════════════════════════════════${NC}"
  echo -e "${BOLD}${CYAN}        GEMINI SYNC TAMAMLANDI - DETAYLI RAPOR${NC}${NC}"
  echo -e "${BOLD}════════════════════════════════════════════════════════════${NC}"
  echo ""

  echo -e "${BOLD}📊 İstatistikler:${NC}"
  echo -e "  ${GREEN}${ICON_SUCCESS} Yeni Kopyalanan${NC}    : ${BOLD}$COPIED${NC}"
  echo -e "  ${CYAN}${ICON_INFO} Güncellenen${NC}        : ${BOLD}$UPDATED${NC}"
  echo -e "  ${YELLOW}${ICON_SKIP} Atlanan${NC}           : ${BOLD}$SKIPPED${NC}"
  echo -e "  ${RED}${ICON_ERROR} Başarısız${NC}          : ${BOLD}$FAILED${NC}"
  echo -e "  ${BLUE}⏱ Toplam Zaman${NC}        : ${BOLD}${elapsed}s${NC}"
  echo ""

  echo -e "${BOLD}📁 Konumlar:${NC}"
  echo -e "  Kaynak: ${CYAN}$SRC${NC}"
  echo -e "  Hedef:  ${CYAN}$DST${NC}"
  echo -e "  Log:    ${CYAN}$LOG_FILE${NC}"
  echo ""

  if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}${BOLD}✓ Tüm işlemler başarıyla tamamlandı!${NC}${NC}"
  else
    echo -e "${YELLOW}${BOLD}⚠ $FAILED işlem başarısız oldu. Log dosyasını kontrol edin.${NC}${NC}"
  fi

  echo -e "${BOLD}════════════════════════════════════════════════════════════${NC}"
  echo ""
}

# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════
main() {
  echo -e "${BOLD}${CYAN}"
  echo "╔════════════════════════════════════════════════════════════╗"
  echo "║         🎯 GEMINI SKILLS SYNC BAŞLATILIYOR               ║"
  echo "╚════════════════════════════════════════════════════════════╝"
  echo -e "${NC}"

  TMPDIR=$(mktemp -d)
  trap "rm -rf '$TMPDIR'" EXIT

  log "INFO" "GitHub'dan en güncel versiyon çekiliyor..."
  if ! git clone --depth 1 https://github.com/ozkayhan/ozskills.git "$TMPDIR" 2>>"$LOG_FILE"; then
    log "ERROR" "GitHub'dan clone başarısız"
    exit 1
  fi

  SRC="$TMPDIR/skills"
  DST="$HOME/.gemini/config/skills"

  # Prerequisites
  if ! check_prerequisites; then
    log "ERROR" "Ön koşul kontrolü başarısız"
    exit 1
  fi

  echo ""

  # Create destination
  if ! create_destination; then
    log "ERROR" "Hedef dizin hazırlama başarısız"
    exit 1
  fi

  echo ""
  log "INFO" "Skills senkronize ediliyor..."
  echo ""

  # Process skills
  local skill_count=$(find "$SRC" -maxdepth 1 -type d ! -name "skills" | wc -l)
  local current=0

  for skill in "$SRC"/*/; do
    ((current++))
    progress_bar "$current" "$skill_count"
    sync_skill "$skill" || true
  done

  echo ""
  echo ""

  # Print summary
  print_summary

  # Return exit code based on failures
  [ $FAILED -eq 0 ] && exit 0 || exit 1
}

main "$@"
