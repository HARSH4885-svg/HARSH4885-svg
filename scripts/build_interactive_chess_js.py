#!/usr/bin/env python3
"""
Build scripts/preview/interactive_chess.js for Levitsky vs. Frank Marshall (1912).
Features:
- Main position after 23... Qg3!! (FEN: 5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w - - 2 24)
- Interactive tactical variations:
  * Var 1: 24. hxg3 Ne2# (h-file checkmate)
  * Var 2: 24. fxg3 Ne2+ 25. Kh1 Rxf1# (f-file back-rank checkmate)
  * Var 3: 24. Qxg3 Ne2+ 25. Kh1 Nxg3+ (Royal fork winning Queen)
- Interactive board clicking on h2, f2, g5 to trigger refutations
- Move replay stepping through final sequence (22. Qg5, 22... Rxh3, 23. Rc5, 23... Qg3!!)
- Reset to 23... Qg3!!
- Dual theme support (Dark / Light)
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
 * Interactive Chessboard Engine for Live Preview
 * Stepan Levitsky vs. Frank Marshall (Breslau, 1912 — French Defence)
 * Features Marshall's immortal queen offer: 23... Qg3!!
 */

const STAUNTON_PIECES = {pieces_json};

// Main position immediately after 23... Qg3!! (White to move)
// FEN: 5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w - - 2 24
const MARSHALL_MAIN = {{
  '0,5': 'r_black', '0,6': 'k_black',
  '1,0': 'p_black', '1,1': 'p_black', '1,6': 'p_black', '1,7': 'p_black',
  '2,4': 'p_black',
  '3,2': 'r_white', '3,6': 'q_white',
  '4,3': 'n_black',
  '5,6': 'q_black', '5,7': 'r_black',
  '6,0': 'p_white', '6,2': 'p_white', '6,5': 'p_white', '6,6': 'p_white', '6,7': 'p_white',
  '7,5': 'r_white', '7,6': 'k_white'
}};

// Position before Marshall's move (after 23. Rc5, Black to play 23... Qg3!!)
const MARSHALL_PRE_MOVE = {{
  '0,5': 'r_black', '0,6': 'k_black',
  '1,0': 'p_black', '1,1': 'p_black', '1,6': 'p_black', '1,7': 'p_black',
  '2,4': 'p_black',
  '3,2': 'r_white', '3,6': 'q_white',
  '4,3': 'n_black',
  '5,2': 'q_black', // Queen still on c3!
  '5,7': 'r_black',
  '6,0': 'p_white', '6,2': 'p_white', '6,5': 'p_white', '6,6': 'p_white', '6,7': 'p_white',
  '7,5': 'r_white', '7,6': 'k_white'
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
    evalPill: '#E3B341',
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
    evalPill: '#8A6D2F',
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
    this.boardState = {{ ...MARSHALL_MAIN }};
    this.currentMode = 'main'; // 'main', 'var1', 'var2', 'var3', 'replay'
    this.selectedSq = null;
    this.legalMoves = [];
    this.statusMessage = 'Marshall has just played 23... Qg3!! (White to move). Select a variation below to see the refutation!';
    this.activeVariation = null;
    this.viewMode = 'interactive';
    
    this.render();
  }}

  setTheme(theme) {{
    this.currentTheme = theme;
    this.updateColors();
  }}

  resetToMain() {{
    this.boardState = {{ ...MARSHALL_MAIN }};
    this.currentMode = 'main';
    this.activeVariation = null;
    this.selectedSq = null;
    this.legalMoves = [];
    this.statusMessage = 'Marshall has played 23... Qg3!! — The Queen offer capturable 3 ways, all losing!';
    this.renderBoard();
    this.updatePanel();
  }}

  playVariation(varNum) {{
    this.activeVariation = varNum;
    this.selectedSq = null;
    this.legalMoves = [];

    if (varNum === 1) {{
      // Var 1: 24. hxg3 Ne2#
      this.currentMode = 'var1';
      this.boardState = {{ ...MARSHALL_MAIN }};
      delete this.boardState['6,7']; // h2 pawn takes g3
      this.boardState['5,6'] = 'p_white';
      
      this.statusMessage = '24. hxg3 played. Black responds with 24... Ne2# (Checkmate!)';
      this.renderBoard();
      this.updatePanel();

      setTimeout(() => {{
        delete this.boardState['4,3']; // d4 knight to e2
        this.boardState['6,4'] = 'n_black';
        this.statusMessage = '🏆 24. hxg3 Ne2# — Checkmate! The open h-file rook on h3 seals the king.';
        this.renderBoard();
        this.updatePanel();
      }}, 650);

    }} else if (varNum === 2) {{
      // Var 2: 24. fxg3 Ne2+ 25. Kh1 Rxf1#
      this.currentMode = 'var2';
      this.boardState = {{ ...MARSHALL_MAIN }};
      delete this.boardState['6,5']; // f2 pawn takes g3
      this.boardState['5,6'] = 'p_white';

      this.statusMessage = '24. fxg3 played. Black responds 24... Ne2+...';
      this.renderBoard();
      this.updatePanel();

      setTimeout(() => {{
        delete this.boardState['4,3'];
        this.boardState['6,4'] = 'n_black'; // Ne2+
        delete this.boardState['7,6'];
        this.boardState['7,7'] = 'k_white'; // 25. Kh1
        this.statusMessage = '24... Ne2+ 25. Kh1... Black now plays 25... Rxf1#!';
        this.renderBoard();
        this.updatePanel();

        setTimeout(() => {{
          delete this.boardState['0,5']; // f8 rook captures f1 rook
          this.boardState['7,5'] = 'r_black';
          this.statusMessage = '🏆 24. fxg3 Ne2+ 25. Kh1 Rxf1# — Checkmate! Back-rank checkmate on f1.';
          this.renderBoard();
          this.updatePanel();
        }}, 700);
      }}, 650);

    }} else if (varNum === 3) {{
      // Var 3: 24. Qxg3 Ne2+ 25. Kh1 Nxg3+
      this.currentMode = 'var3';
      this.boardState = {{ ...MARSHALL_MAIN }};
      delete this.boardState['3,6']; // g5 queen takes g3
      this.boardState['5,6'] = 'q_white';

      this.statusMessage = '24. Qxg3 played. Black forks King and Queen with 24... Ne2+!';
      this.renderBoard();
      this.updatePanel();

      setTimeout(() => {{
        delete this.boardState['4,3'];
        this.boardState['6,4'] = 'n_black'; // Ne2+
        delete this.boardState['7,6'];
        this.boardState['7,7'] = 'k_white'; // 25. Kh1
        this.statusMessage = '25. Kh1 forced. Black now captures Queen: 25... Nxg3+!';
        this.renderBoard();
        this.updatePanel();

        setTimeout(() => {{
          delete this.boardState['6,4'];
          this.boardState['5,6'] = 'n_black'; // Knight takes Queen on g3
          this.statusMessage = '🏆 24. Qxg3 Ne2+ 25. Kh1 Nxg3+ — Black wins White Queen with overwhelming material.';
          this.renderBoard();
          this.updatePanel();
        }}, 700);
      }}, 650);
    }}
  }}

  playMarshallQueenOffer() {{
    this.boardState = {{ ...MARSHALL_PRE_MOVE }};
    this.currentMode = 'replay';
    this.activeVariation = null;
    this.statusMessage = 'Position after 23. Rc5. Marshall prepares 23... Qg3!!...';
    this.renderBoard();
    this.updatePanel();

    setTimeout(() => {{
      delete this.boardState['5,2'];
      this.boardState['5,6'] = 'q_black';
      this.statusMessage = '⚡ 23... Qg3!! Marshall drops Queen directly into the triple capture line!';
      this.renderBoard();
      this.updatePanel();
    }}, 800);
  }}

  selectSquare(r, c) {{
    const key = `${{r}},${{c}}`;
    const piece = this.boardState[key];

    // If destination is in legal moves
    if (this.selectedSq && this.legalMoves.some(m => m.r === r && m.c === c)) {{
      const move = this.legalMoves.find(m => m.r === r && m.c === c);
      if (move.varNum) {{
        this.playVariation(move.varNum);
        return;
      }}
    }}

    // When on main position, clicking the white attackers of g3 shows their capture line
    if (this.currentMode === 'main') {{
      if (r === 6 && c === 7) {{ // h2 pawn
        this.selectedSq = {{ r, c, piece }};
        this.legalMoves = [{{ r: 5, c: 6, varNum: 1, note: '24. hxg3 (Leads to Ne2#)' }}];
        this.renderBoard();
        return;
      }} else if (r === 6 && c === 5) {{ // f2 pawn
        this.selectedSq = {{ r, c, piece }};
        this.legalMoves = [{{ r: 5, c: 6, varNum: 2, note: '24. fxg3 (Leads to Rxf1#)' }}];
        this.renderBoard();
        return;
      }} else if (r === 3 && c === 6) {{ // g5 queen
        this.selectedSq = {{ r, c, piece }};
        this.legalMoves = [{{ r: 5, c: 6, varNum: 3, note: '24. Qxg3 (Loses Queen to Ne2+)' }}];
        this.renderBoard();
        return;
      }} else if (r === 5 && c === 6) {{ // Black queen on g3
        this.statusMessage = '👑 23... Qg3!! Frank Marshall\\'s legendary Queen offer. Click h2, f2, or g5 to test White captures!';
        this.selectedSq = {{ r, c, piece }};
        this.legalMoves = [];
        this.renderBoard();
        return;
      }}
    }}

    this.selectedSq = null;
    this.legalMoves = [];
    this.renderBoard();
  }}

  render() {{
    const styles = THEME_STYLES[this.currentTheme];

    this.container.innerHTML = `
      <div class="chess-widget-casing" style="background: ${{styles.cardBg}}; border: 1.2px solid ${{styles.cardBorder}}; border-radius: 10px; padding: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.15);">
        <div class="chess-toolbar" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid ${{styles.cardBorder}};">
          <div style="display: flex; align-items: center; gap: 10px;">
            <span style="background: ${{styles.textGold}}24; color: ${{styles.textGold}}; font-family: monospace; font-size: 10px; font-weight: 700; padding: 4px 8px; border-radius: 6px;">♟ INTERACTIVE ENGINE</span>
            <span style="font-size: 13px; font-weight: 600; color: ${{styles.textPrimary}};">Levitsky vs. Marshall (1912)</span>
          </div>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <button class="c-btn" id="chess-btn-reset" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; cursor: pointer;">↺ Reset (23...Qg3!!)</button>
            <button class="c-btn" id="chess-btn-replay" style="background: ${{styles.btnBg}}; border: 1px solid ${{styles.btnBorder}}; color: ${{styles.btnText}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; cursor: pointer;">⚡ Replay 23...Qg3!!</button>
            <button class="c-btn" id="chess-btn-var1" style="background: ${{styles.textGold}}22; border: 1px solid ${{styles.textGold}}; color: ${{styles.textGold}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">▶ Var 1: 24.hxg3</button>
            <button class="c-btn" id="chess-btn-var2" style="background: ${{styles.textGold}}22; border: 1px solid ${{styles.textGold}}; color: ${{styles.textGold}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">▶ Var 2: 24.fxg3</button>
            <button class="c-btn" id="chess-btn-var3" style="background: ${{styles.textGold}}22; border: 1px solid ${{styles.textGold}}; color: ${{styles.textGold}}; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">▶ Var 3: 24.Qxg3</button>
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
          <span>ℹ️ <b>Live Preview Interactive Mode:</b> Click variation buttons above or click White pieces on the board to watch the refutations. On github.com, GitHub's markdown sanitizer disables scripts, so the dual-theme SVG with collapsible analysis is displayed.</span>
        </div>
      </div>
    `;

    this.container.querySelector('#chess-btn-reset').onclick = () => this.resetToMain();
    this.container.querySelector('#chess-btn-replay').onclick = () => this.playMarshallQueenOffer();
    this.container.querySelector('#chess-btn-var1').onclick = () => this.playVariation(1);
    this.container.querySelector('#chess-btn-var2').onclick = () => this.playVariation(2);
    this.container.querySelector('#chess-btn-var3').onclick = () => this.playVariation(3);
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

        // Is this the focal queen square g3?
        const isMarshallQueen = (r === 5 && c === 6 && piece === 'q_black');

        let coordMarkup = '';
        if (c === 0) coordMarkup += `<span class="rank-label" style="position: absolute; top: 2px; left: 3px; font-size: 9px; font-family: monospace; font-weight: 700; color: ${{styles.coordText}}; opacity: 0.8; pointer-events: none;">${{ranks[r]}}</span>`;
        if (r === 7) coordMarkup += `<span class="file-label" style="position: absolute; bottom: 2px; right: 3px; font-size: 9px; font-family: monospace; font-weight: 700; color: ${{styles.coordText}}; opacity: 0.8; pointer-events: none;">${{files[c]}}</span>`;

        let overlayStyle = '';
        if (isSelected) {{
          overlayStyle = `box-shadow: inset 0 0 0 3px ${{styles.textGold}}; background-color: ${{styles.sqSelected}} !important;`;
        }} else if (isMarshallQueen && this.currentMode === 'main') {{
          // Glowing tactical border around Marshall's Queen
          overlayStyle = `box-shadow: inset 0 0 0 2.5px ${{styles.textGold}};`;
        }}

        let targetMarkup = '';
        if (legalMove) {{
          targetMarkup = `<div class="target-ring" style="position: absolute; inset: 4px; border: 2.5px dashed ${{styles.sqLegalRing}}; border-radius: 50%; pointer-events: none;"></div>`;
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

    let evalBadge = '0–1';
    let evalStatus = 'BLACK PLAYED 23... Qg3!!';
    let evalDetail = 'Marshall Queen Offer · White Resigns';

    if (this.currentMode === 'var1') {{
      evalBadge = '#M1';
      evalStatus = 'VAR 1: 24. hxg3 Ne2# DELIVERED';
      evalDetail = 'Checkmate via unblocked h-file Rook';
    }} else if (this.currentMode === 'var2') {{
      evalBadge = '#M1';
      evalStatus = 'VAR 2: 24. fxg3 Ne2+ 25. Kh1 Rxf1#';
      evalDetail = 'Back-rank Checkmate on f1';
    }} else if (this.currentMode === 'var3') {{
      evalBadge = '-8.5';
      evalStatus = 'VAR 3: 24. Qxg3 Ne2+ 25. Kh1 Nxg3+';
      evalDetail = 'Royal fork wins Queen decisively';
    }}

    const v1Active = this.currentMode === 'var1';
    const v2Active = this.currentMode === 'var2';
    const v3Active = this.currentMode === 'var3';

    panelEl.innerHTML = `
      <div class="panel-card" style="background: ${{styles.panelBg}}; border: 1px solid ${{styles.panelBorder}}; border-radius: 8px; padding: 18px; width: 380px; box-sizing: border-box; display: flex; flex-direction: column; gap: 12px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span style="background: ${{styles.textGold}}24; color: ${{styles.textGold}}; font-family: monospace; font-size: 9.5px; font-weight: 700; padding: 3px 8px; border-radius: 10px;">IMMORTAL BRILLIANCY</span>
          <span style="color: ${{styles.textMuted}}; font-family: monospace; font-size: 8.5px;">BRESLAU · 1912</span>
        </div>

        <div>
          <div style="font-family: Georgia, serif; font-size: 18px; font-weight: 700; color: ${{styles.textPrimary}};">Levitsky vs. Frank Marshall</div>
          <div style="font-size: 11px; color: ${{styles.textMuted}}; margin-top: 2px;">French Defence · Marshall's Legendary 23... Qg3!!</div>
        </div>

        <!-- Evaluation Box -->
        <div style="background: ${{styles.cardBg}}; border: 1px solid ${{styles.panelBorder}}; border-radius: 6px; padding: 8px 12px; display: flex; align-items: center; gap: 12px;">
          <div style="background: ${{styles.evalPill}}; color: ${{styles.evalText}}; font-family: monospace; font-weight: 800; font-size: 11px; padding: 4px 8px; border-radius: 4px;">${{evalBadge}}</div>
          <div>
            <div style="font-family: monospace; font-size: 10px; font-weight: 700; color: ${{styles.textPrimary}};">${{evalStatus}}</div>
            <div style="font-family: monospace; font-size: 8.5px; color: ${{styles.textMuted}};">${{evalDetail}}</div>
          </div>
        </div>

        <!-- Variation Selection List -->
        <div style="display: flex; flex-direction: column; gap: 6px;">
          <div style="font-family: monospace; font-size: 9.5px; font-weight: 700; color: ${{styles.textGold}}; letter-spacing: 0.5px;">THREE QUEEN CAPTURES — ALL REFUTED</div>
          
          <div onclick="window.activeChessInstance.playVariation(1)" style="cursor: pointer; background: ${{v1Active ? styles.textGold + '30' : styles.cardBg}}; border: 1px solid ${{v1Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10px; align-items: center;">
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 700;">24. hxg3</span>
            <span style="color: #2EA043; font-family: monospace; font-weight: 800;">Ne2#</span>
            <span style="color: ${{styles.textMuted}}; font-size: 9.5px; margin-left: auto;">Open h-file checkmate</span>
          </div>

          <div onclick="window.activeChessInstance.playVariation(2)" style="cursor: pointer; background: ${{v2Active ? styles.textGold + '30' : styles.cardBg}}; border: 1px solid ${{v2Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10px; align-items: center;">
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 700;">24. fxg3</span>
            <span style="color: ${{styles.textPrimary}}; font-family: monospace;">Ne2+ 25.Kh1</span>
            <span style="color: #2EA043; font-family: monospace; font-weight: 800;">Rxf1#</span>
            <span style="color: ${{styles.textMuted}}; font-size: 9.5px; margin-left: auto;">f-file mate</span>
          </div>

          <div onclick="window.activeChessInstance.playVariation(3)" style="cursor: pointer; background: ${{v3Active ? styles.textGold + '30' : styles.cardBg}}; border: 1px solid ${{v3Active ? styles.textGold : styles.panelBorder}}; padding: 6px 10px; border-radius: 4px; display: flex; gap: 8px; font-size: 10px; align-items: center;">
            <span style="color: ${{styles.textGold}}; font-family: monospace; font-weight: 700;">24. Qxg3</span>
            <span style="color: ${{styles.textPrimary}}; font-family: monospace;">Ne2+ 25.Kh1</span>
            <span style="color: ${{styles.textPrimary}}; font-family: monospace; font-weight: 700;">Nxg3+</span>
            <span style="color: ${{styles.textMuted}}; font-size: 9.5px; margin-left: auto;">Wins Queen</span>
          </div>
        </div>

        <div style="border-top: 1px solid ${{styles.panelBorder}}; padding-top: 8px;">
          <div style="font-size: 9.5px; color: ${{styles.textMuted}}; font-style: italic; line-height: 1.4;">
            "Traditionally celebrated as 'The Gold Coins Game' (popular lore holds that spectators showered the board with gold coins, though accounts differ). Pure deflection."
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
