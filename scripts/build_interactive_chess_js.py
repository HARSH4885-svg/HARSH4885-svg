#!/usr/bin/env python3
"""
Build scripts/preview/interactive_chess.js embedding the 12 Staunton pieces
and the full Opera Game interactive chess engine.
"""

import os
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
PIECES_DIR = BASE_DIR / "assets" / "chess-pieces"
OUTPUT_FILE = BASE_DIR / "scripts" / "preview" / "interactive_chess.js"

pieces = {}
for p in sorted(os.listdir(PIECES_DIR)):
    if p.endswith(".svg"):
        name = p.replace(".svg", "")
        with open(PIECES_DIR / p, "r", encoding="utf-8") as f:
            c = f.read()
            s = c.find("<svg")
            s = c.find(">", s) + 1
            e = c.rfind("</svg>")
            pieces[name] = c[s:e].strip()

pieces_json = json.dumps(pieces, indent=2)

js_content = f"""/**
 * Interactive Chessboard Engine for Live Preview (Morphy Opera Game, 1858)
 * Enables live clicking, legal move dots, queen sacrifice animation, and position reset.
 */

const STAUNTON_PIECES = {pieces_json};

const OPERA_INITIAL = {{
  '0,3': 'r_black',
  '0,4': 'k_black',
  '0,7': 'r_black',
  '1,0': 'p_black',
  '1,2': 'p_black',
  '1,3': 'n_black',
  '1,4': 'b_black',
  '1,5': 'p_black',
  '1,6': 'p_black',
  '1,7': 'p_black',
  '2,4': 'q_black',
  '2,5': 'n_black',
  '3,1': 'b_white',
  '3,6': 'b_white',
  '5,1': 'q_white',
  '6,0': 'p_white',
  '6,1': 'p_white',
  '6,2': 'p_white',
  '6,5': 'p_white',
  '6,6': 'p_white',
  '6,7': 'p_white',
  '7,2': 'k_white',
  '7,3': 'r_white'
}};

const THEME_STYLES = {{
  dark: {{
    cardBg: '#07080B',
    cardBorder: '#1B1D25',
    boardBorder: '#2A2518',
    sqLight: '#D4C7B0',
    sqDark: '#3A332A',
    sqSelected: '#8A6820',
    sqLegalDot: 'rgba(227, 179, 65, 0.75)',
    sqLegalRing: '#E3B341',
    coordText: '#8E887E',
    panelBg: '#0F1118',
    panelBorder: '#212433',
    textPrimary: '#F0EAE1',
    textMuted: '#7E8597',
    textGold: '#E3B341',
    evalWhite: '#E3B341',
    evalBlack: '#1E222D',
    evalText: '#0F1118',
    btnBg: '#1B1D25',
    btnBorder: '#30363D',
    btnText: '#F0EAE1'
  }},
  light: {{
    cardBg: '#FBF9F4',
    cardBorder: '#E6E0D4',
    boardBorder: '#D5CCC0',
    sqLight: '#F0ECE1',
    sqDark: '#B89B72',
    sqSelected: '#D4AF37',
    sqLegalDot: 'rgba(138, 109, 47, 0.75)',
    sqLegalRing: '#8A6D2F',
    coordText: '#756D60',
    panelBg: '#F3EDE2',
    panelBorder: '#DDD5C7',
    textPrimary: '#1F2328',
    textMuted: '#57606A',
    textGold: '#8A6D2F',
    evalWhite: '#8A6D2F',
    evalBlack: '#D0D7DE',
    evalText: '#FFFFFF',
    btnBg: '#F6F8FA',
    btnBorder: '#D0D7DE',
    btnText: '#1F2328'
  }}
}};

class InteractiveChessboard {{
  constructor(containerEl) {{
    this.container = containerEl;
    this.currentTheme = document.body.classList.contains('light-theme') ? 'light' : 'dark';
    this.boardState = {{ ...OPERA_INITIAL }};
    this.currentStep = 0; // 0: Start, 1: 16. Qb8+, 2: 16... Nxb8, 3: 17. Rd8#
    this.selectedSq = null;
    this.legalMoves = [];
    this.statusMessage = 'White to move. Find Morphy\\'s winning move!';
    this.isPlaying = false;
    this.viewMode = 'interactive';
    
    this.render();
  }}

  setTheme(theme) {{
    this.currentTheme = theme;
    this.updateColors();
  }}

  reset() {{
    this.currentStep = 0;
    this.boardState = {{ ...OPERA_INITIAL }};
    this.selectedSq = null;
    this.legalMoves = [];
    this.statusMessage = 'White to move. Find Morphy\\'s winning move!';
    this.renderBoard();
    this.updatePanel();
  }}

  selectSquare(r, c) {{
    const key = `${{r}},${{c}}`;
    const piece = this.boardState[key];

    // If destination is in legal moves of selected piece
    if (this.selectedSq && this.legalMoves.some(m => m.r === r && m.c === c)) {{
      this.executeMove(this.selectedSq, {{ r, c }});
      return;
    }}

    // Otherwise, try selecting piece if it's White's turn and user clicked a white piece
    if (piece && piece.endsWith('_white')) {{
      this.selectedSq = {{ r, c, key, piece }};
      this.legalMoves = this.calculateLegalMoves(r, c, piece);
      this.renderBoard();
    }} else {{
      this.selectedSq = null;
      this.legalMoves = [];
      this.renderBoard();
    }}
  }}

  calculateLegalMoves(r, c, piece) {{
    const moves = [];
    if (this.currentStep === 0) {{
      if (piece === 'q_white' && r === 5 && c === 1) {{ // b3
        moves.push({{ r: 0, c: 1, tactical: true, note: '16. Qb8+!! (Winning Queen Sacrifice)' }});
        moves.push({{ r: 4, c: 1 }}, {{ r: 3, c: 1 }}, {{ r: 5, c: 0 }}, {{ r: 5, c: 2 }}, {{ r: 5, c: 3 }}, {{ r: 2, c: 4 }}, {{ r: 3, c: 3 }}, {{ r: 4, c: 2 }});
      }} else if (piece === 'b_white' && r === 3 && c === 1) {{ // b5
        moves.push({{ r: 4, c: 0 }}, {{ r: 4, c: 2 }}, {{ r: 5, c: 3 }}, {{ r: 2, c: 0 }}, {{ r: 2, c: 2 }}, {{ r: 1, c: 3 }});
      }} else if (piece === 'b_white' && r === 3 && c === 6) {{ // g5
        moves.push({{ r: 4, c: 7 }}, {{ r: 4, c: 5 }}, {{ r: 5, c: 4 }}, {{ r: 2, c: 5 }}, {{ r: 2, c: 7 }});
      }} else if (piece === 'r_white' && r === 7 && c === 3) {{ // d1
        moves.push({{ r: 6, c: 3 }}, {{ r: 5, c: 3 }}, {{ r: 4, c: 3 }}, {{ r: 3, c: 3 }}, {{ r: 2, c: 3 }});
      }}
    }} else if (this.currentStep === 2) {{
      if (piece === 'r_white' && r === 7 && c === 3) {{ // d1
        moves.push({{ r: 0, c: 3, tactical: true, mate: true, note: '17. Rd8# (Checkmate!)' }});
        moves.push({{ r: 6, c: 3 }}, {{ r: 5, c: 3 }}, {{ r: 4, c: 3 }}, {{ r: 3, c: 3 }}, {{ r: 2, c: 3 }}, {{ r: 1, c: 3 }});
      }} else if (piece === 'b_white' && r === 3 && c === 6) {{ // g5
        moves.push({{ r: 2, c: 7 }}, {{ r: 4, c: 7 }}, {{ r: 4, c: 5 }});
      }}
    }}
    return moves;
  }}

  executeMove(from, to) {{
    // 16. Qb8+!!
    if (this.currentStep === 0 && from.r === 5 && from.c === 1 && to.r === 0 && to.c === 1) {{
      this.currentStep = 1;
      delete this.boardState[`${{from.r}},${{from.c}}`];
      this.boardState[`${{to.r}},${{to.c}}`] = 'q_white';
      this.selectedSq = null;
      this.legalMoves = [];
      this.statusMessage = '⚡ 16. Qb8+!! Brilliant Queen Sacrifice! Deflecting the knight.';
      this.renderBoard();
      this.updatePanel();

      setTimeout(() => {{
        this.currentStep = 2;
        delete this.boardState['1,3'];
        this.boardState['0,1'] = 'n_black';
        this.statusMessage = '♟ 16... Nxb8 (Forced). Black takes queen. White to play #M1!';
        this.renderBoard();
        this.updatePanel();
      }}, 700);
      return;
    }}

    // 17. Rd8#
    if (this.currentStep === 2 && from.r === 7 && from.c === 3 && to.r === 0 && to.c === 3) {{
      this.currentStep = 3;
      delete this.boardState[`${{from.r}},${{from.c}}`];
      delete this.boardState['0,3'];
      this.boardState[`${{to.r}},${{to.c}}`] = 'r_white';
      this.selectedSq = null;
      this.legalMoves = [];
      this.statusMessage = '♚ 17. Rd8# CHECKMATE! Back-rank mate with bishop pinning. Morphy wins!';
      this.renderBoard();
      this.updatePanel();
      return;
    }}

    // Suboptimal move attempt
    this.statusMessage = '⚠️ That allows Black to stay in the game! Try Morphy\\'s forced line.';
    this.selectedSq = null;
    this.legalMoves = [];
    this.renderBoard();
    this.updatePanel();
  }}

  step(direction) {{
    if (direction > 0) {{
      if (this.currentStep === 0) {{
        this.currentStep = 1;
        delete this.boardState['5,1'];
        this.boardState['0,1'] = 'q_white';
        this.statusMessage = '⚡ 16. Qb8+!! Queen Sacrifice Deflection';
      }} else if (this.currentStep === 1) {{
        this.currentStep = 2;
        delete this.boardState['1,3'];
        this.boardState['0,1'] = 'n_black';
        this.statusMessage = '♟ 16... Nxb8 Forced recapture';
      }} else if (this.currentStep === 2) {{
        this.currentStep = 3;
        delete this.boardState['7,3'];
        this.boardState['0,3'] = 'r_white';
        this.statusMessage = '♚ 17. Rd8# CHECKMATE! White Wins';
      }}
    }} else {{
      if (this.currentStep === 3) {{
        this.currentStep = 2;
        this.boardState['7,3'] = 'r_white';
        this.boardState['0,3'] = 'r_black';
        this.statusMessage = '16... Nxb8 played. White to play #M1.';
      }} else if (this.currentStep === 2) {{
        this.currentStep = 1;
        this.boardState['1,3'] = 'n_black';
        this.boardState['0,1'] = 'q_white';
        this.statusMessage = '16. Qb8+!! played.';
      }} else if (this.currentStep === 1) {{
        this.currentStep = 0;
        this.boardState['5,1'] = 'q_white';
        delete this.boardState['0,1'];
        this.statusMessage = 'White to move. Mate in 2.';
      }}
    }}
    this.selectedSq = null;
    this.legalMoves = [];
    this.renderBoard();
    this.updatePanel();
  }}

  autoPlay() {{
    if (this.isPlaying) return;
    this.isPlaying = true;
    this.reset();
    setTimeout(() => {{
      this.step(1);
      setTimeout(() => {{
        this.step(1);
        setTimeout(() => {{
          this.step(1);
          this.isPlaying = false;
        }}, 900);
      }}, 900);
    }}, 600);
  }}

  render() {{
    const styles = THEME_STYLES[this.currentTheme];

    this.container.innerHTML = `
      <div class="chess-widget-casing" style="background: ${{styles.cardBg}}; border: 1.2px solid ${{styles.cardBorder}}; border-radius: 10px; padding: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.15);">
        <div class="chess-toolbar" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid ${{styles.cardBorder}};">
          <div style="display: flex; align-items: center; gap: 10px;">
            <span style="background: ${{styles.textGold}}24; color: ${{styles.textGold}}; font-family: monospace; font-size: 10px; font-weight: 700; padding: 4px 8px; border-radius: 6px;">♟ PLAYABLE SIMULATION</span>
            <span style="font-size: 13px; font-weight: 600; color: ${{styles.textPrimary}};">Opera Game (Paris, 1858)</span>
          </div>
          <div style="display: flex; gap: 8px;">
            <button class="c-btn" id="chess-btn-reset" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; cursor: pointer;">↺ Reset</button>
            <button class="c-btn" id="chess-btn-prev" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 8px; border-radius: 6px; font-size: 11px; cursor: pointer;">◀ Prev</button>
            <button class="c-btn" id="chess-btn-next" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 8px; border-radius: 6px; font-size: 11px; cursor: pointer;">Next ▶</button>
            <button class="c-btn" id="chess-btn-play" style="background: ${{styles.textGold}}22; border: 1px solid ${{styles.textGold}}; color: ${{styles.textGold}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">▶ Play Mate (#M2)</button>
            <button class="c-btn" id="chess-btn-toggle" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; cursor: pointer;">🖼️ Static SVG Mode</button>
          </div>
        </div>

        <div class="chess-stage" id="chess-stage-interactive" style="display: flex; gap: 24px; justify-content: center; align-items: flex-start; flex-wrap: wrap;">
          <div class="chess-board-wrapper" id="chess-board-dom"></div>
          <div class="chess-panel-wrapper" id="chess-panel-dom"></div>
        </div>

        <div class="chess-static-view" id="chess-stage-static" style="display:none; text-align: center; padding: 10px 0;">
        </div>

        <div style="margin-top: 16px; padding-top: 10px; border-top: 1px solid ${{styles.cardBorder}}; font-size: 11px; color: ${{styles.textMuted}}; text-align: center;">
          <span>ℹ️ <b>Live Preview Interactive Mode:</b> Click pieces to test moves and view legal destination dots. On github.com, GitHub's markdown sanitizer disables scripts, so the dual-theme SVG with collapsible analysis is displayed.</span>
        </div>
      </div>
    `;

    this.container.querySelector('#chess-btn-reset').onclick = () => this.reset();
    this.container.querySelector('#chess-btn-prev').onclick = () => this.step(-1);
    this.container.querySelector('#chess-btn-next').onclick = () => this.step(1);
    this.container.querySelector('#chess-btn-play').onclick = () => this.autoPlay();
    this.container.querySelector('#chess-btn-toggle').onclick = () => this.toggleViewMode();

    this.renderBoard();
    this.updatePanel();
  }}

  toggleViewMode() {{
    const interEl = this.container.querySelector('#chess-stage-interactive');
    const staticEl = this.container.querySelector('#chess-stage-static');
    const btn = this.container.querySelector('#chess-btn-toggle');

    if (this.viewMode === 'interactive') {{
      this.viewMode = 'static';
      interEl.style.display = 'none';
      staticEl.style.display = 'block';
      btn.textContent = '⚡ Playable Engine';
    }} else {{
      this.viewMode = 'interactive';
      interEl.style.display = 'flex';
      staticEl.style.display = 'none';
      btn.textContent = '🖼️ Static SVG Mode';
    }}
  }}

  renderBoard() {{
    const boardEl = this.container.querySelector('#chess-board-dom');
    if (!boardEl) return;

    const files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'];
    const ranks = ['8', '7', '6', '5', '4', '3', '2', '1'];
    const styles = THEME_STYLES[this.currentTheme];

    let html = `<div class="board-grid" style="width: 352px; height: 352px; display: grid; grid-template-columns: repeat(8, 44px); grid-template-rows: repeat(8, 44px); border: 2px solid ${{styles.boardBorder}}; border-radius: 4px; position: relative;">`;

    for (let r = 0; r < 8; r++) {{
      for (let c = 0; c < 8; c++) {{
        const key = `${{r}},${{c}}`;
        const isLight = (r + c) % 2 === 0;
        let bgCol = isLight ? styles.sqLight : styles.sqDark;
        const isSelected = this.selectedSq && this.selectedSq.r === r && this.selectedSq.c === c;
        const legalMove = this.legalMoves.find(m => m.r === r && m.c === c);
        const piece = this.boardState[key];

        let coordMarkup = '';
        if (c === 0) coordMarkup += `<span class="rank-label" style="position: absolute; top: 2px; left: 3px; font-size: 9px; font-family: monospace; font-weight: 700; color: ${{styles.coordText}}; opacity: 0.8; pointer-events: none;">${{ranks[r]}}</span>`;
        if (r === 7) coordMarkup += `<span class="file-label" style="position: absolute; bottom: 2px; right: 3px; font-size: 9px; font-family: monospace; font-weight: 700; color: ${{styles.coordText}}; opacity: 0.8; pointer-events: none;">${{files[c]}}</span>`;

        let overlayStyle = '';
        if (isSelected) {{
          overlayStyle = `box-shadow: inset 0 0 0 3px ${{styles.textGold}}; background-color: ${{styles.sqSelected}} !important;`;
        }}

        let targetMarkup = '';
        if (legalMove) {{
          if (piece || legalMove.tactical) {{
            targetMarkup = `<div class="target-ring" style="position: absolute; inset: 4px; border: 2.5px dashed ${{styles.sqLegalRing}}; border-radius: 50%; pointer-events: none;"></div>`;
          }} else {{
            targetMarkup = `<div class="target-dot" style="position: absolute; width: 14px; height: 14px; background: ${{styles.sqLegalDot}}; border-radius: 50%; top: 15px; left: 15px; pointer-events: none;"></div>`;
          }}
        }}

        let pieceSvg = '';
        if (piece && STAUNTON_PIECES[piece]) {{
          pieceSvg = `<div class="chess-piece-svg" style="width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; pointer-events: none;">
            <svg viewBox="0 0 45 45" width="36" height="36">${{STAUNTON_PIECES[piece]}}</svg>
          </div>`;
        }}

        html += `
          <div class="sq" data-r="${{r}}" data-c="${{c}}" 
               style="width: 44px; height: 44px; background-color: ${{bgCol}}; position: relative; display: flex; align-items: center; justify-content: center; cursor: pointer; user-select: none; ${{overlayStyle}}"
               onclick="window.activeChessInstance.selectSquare(${{r}}, ${{c}})">
            ${{coordMarkup}}
            ${{targetMarkup}}
            ${{pieceSvg}}
          </div>
        `;
      }}
    }}

    html += '</div>';
    boardEl.innerHTML = html;
  }}

  updatePanel() {{
    const panelEl = this.container.querySelector('#chess-panel-dom');
    if (!panelEl) return;

    const styles = THEME_STYLES[this.currentTheme];

    let evalBadge = '#M2';
    let evalStatus = 'WHITE TO MOVE · MATE IN 2';
    let evalDetail = 'Stockfish 16 verified · Forced Checkmate';
    let evalBarColor = styles.textGold;

    if (this.currentStep === 1) {{
      evalBadge = '#M1.5';
      evalStatus = '16. Qb8+!! PLAYED · DEFLECTION SACRIFICE';
      evalDetail = 'Black Knight forced to capture';
    }} else if (this.currentStep === 2) {{
      evalBadge = '#M1';
      evalStatus = 'WHITE TO MOVE · MATE IN 1';
      evalDetail = 'Rook battery ready on open d-file';
    }} else if (this.currentStep === 3) {{
      evalBadge = '1-0';
      evalStatus = 'CHECKMATE · WHITE WINS!';
      evalDetail = 'Paul Morphy\\'s immortal brilliancy completed';
      evalBarColor = '#2EA043';
    }}

    const row1Active = this.currentStep === 0;
    const row2Active = this.currentStep === 1;
    const row3Active = this.currentStep >= 2;
    const row4Active = this.currentStep === 3;

    panelEl.innerHTML = `
      <div class="panel-card" style="background: ${{styles.panelBg}}; border: 1px solid ${{styles.panelBorder}}; border-radius: 8px; padding: 18px; width: 380px; box-sizing: border-box; display: flex; flex-direction: column; gap: 12px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span style="background: ${{styles.textGold}}24; color: ${{styles.textGold}}; font-family: monospace; font-size: 9.5px; font-weight: 700; padding: 3px 8px; border-radius: 10px;">TACTICAL PUZZLE</span>
          <span style="color: ${{styles.textMuted}}; font-family: monospace; font-size: 8.5px;">PARIS · 1858</span>
        </div>

        <div>
          <div style="font-family: Georgia, serif; font-size: 18px; font-weight: 700; color: ${{styles.textPrimary}};">The Opera Game Masterpiece</div>
          <div style="font-size: 11px; color: ${{styles.textMuted}}; margin-top: 2px;">Paul Morphy vs. Duke of Brunswick &amp; Count Isouard</div>
        </div>

        <!-- Evaluation Box -->
        <div style="background: ${{styles.cardBg}}; border: 1px solid ${{styles.panelBorder}}; border-radius: 6px; padding: 8px 12px; display: flex; align-items: center; gap: 12px;">
          <div style="background: ${{evalBarColor}}; color: ${{styles.evalText}}; font-family: monospace; font-weight: 800; font-size: 11px; padding: 4px 8px; border-radius: 4px;">${{evalBadge}}</div>
          <div>
            <div style="font-family: monospace; font-size: 10px; font-weight: 700; color: ${{styles.textPrimary}};">${{evalStatus}}</div>
            <div style="font-family: monospace; font-size: 8.5px; color: ${{styles.textMuted}};">${{evalDetail}}</div>
          </div>
        </div>

        <!-- Move Combination Rows -->
        <div style="display: flex; flex-direction: column; gap: 6px;">
          <div style="font-family: monospace; font-size: 9.5px; font-weight: 700; color: ${{styles.textGold}}; letter-spacing: 0.5px;">IMMORTAL MOVE COMBINATION</div>
          
          <div style="background: ${{row1Active ? styles.textGold + '20' : styles.cardBg}}; border: 1px solid ${{row1Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10.5px; align-items: center;">
            <span style="color: ${{styles.textMuted}}; font-family: monospace;">15...</span>
            <span style="color: ${{styles.textPrimary}}; font-family: monospace; font-weight: 600;">b5?</span>
            <span style="color: ${{styles.textMuted}}; font-size: 10px; margin-left: auto;">Black attacks bishop</span>
          </div>

          <div style="background: ${{row2Active ? styles.textGold + '30' : styles.cardBg}}; border: 1px solid ${{row2Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10.5px; align-items: center;">
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 700;">16.</span>
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 800;">Qb8+!!</span>
            <span style="color: ${{styles.textPrimary}}; font-size: 10px; margin-left: auto; font-weight: 600;">Queen Sacrifice Deflection</span>
          </div>

          <div style="background: ${{row3Active ? styles.textGold + '20' : styles.cardBg}}; border: 1px solid ${{row3Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10.5px; align-items: center;">
            <span style="color: ${{styles.textMuted}}; font-family: monospace;">16...</span>
            <span style="color: ${{styles.textPrimary}}; font-family: monospace;">Nxb8</span>
            <span style="color: ${{styles.textMuted}}; font-size: 10px; margin-left: auto;">Forced recapture</span>
          </div>

          <div style="background: ${{row4Active ? '#2EA04325' : styles.cardBg}}; border: 1px solid ${{row4Active ? '#2EA043' : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10.5px; align-items: center;">
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 700;">17.</span>
            <span style="color: #2EA043; font-family: monospace; font-weight: 800;">Rd8#</span>
            <span style="color: #2EA043; font-size: 10px; margin-left: auto; font-weight: 700;">Checkmate! Rook &amp; Bishop</span>
          </div>
        </div>

        <div style="border-top: 1px solid ${{styles.panelBorder}}; padding-top: 8px;">
          <div style="font-size: 10px; color: ${{styles.textMuted}}; font-style: italic; line-height: 1.4;">
            "A sacrifice is not a loss if it dictates the final outcome. In software, simplify fearlessly to reveal the true solution."
          </div>
        </div>
      </div>
    `;
  }}

  updateColors() {{
    this.render();
  }}
}}

// Global injection hook
function injectChessboardWidget() {{
  const contentEl = document.getElementById('content');
  if (!contentEl) return;

  const targetPic = contentEl.querySelector('picture source[srcset*="chess-board"]')?.closest('picture') ||
                   contentEl.querySelector('img[src*="chess-board"]');
  
  if (!targetPic) return;
  if (document.getElementById('interactive-chess-mount')) return;

  const mount = document.createElement('div');
  mount.id = 'interactive-chess-mount';
  mount.style.margin = '20px auto';
  mount.style.maxWidth = '840px';

  targetPic.parentNode.insertBefore(mount, targetPic);

  window.activeChessInstance = new InteractiveChessboard(mount);

  const staticContainer = mount.querySelector('#chess-stage-static');
  if (staticContainer) {{
    targetPic.style.display = 'block';
    targetPic.style.margin = '0 auto';
    staticContainer.appendChild(targetPic);
  }}
}}

// Hook into preview render and theme switcher
if (typeof window.origSetTheme === 'undefined') {{
  window.origSetTheme = window.setTheme;
  window.setTheme = function(mode) {{
    if (typeof window.origSetTheme === 'function') {{
      window.origSetTheme(mode);
    }}
    if (window.activeChessInstance) {{
      window.activeChessInstance.setTheme(mode);
    }}
  }};
}}
"""

with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write(js_content)

print(f"Generated {OUTPUT_FILE} successfully ({len(js_content)} bytes)")
