; Programa do Neander (endereço: instrução)
; ---
  0: LDA 129
  2: NOT
  3: ADD 133
  5: STA 132
  7: LDA 136
  9: STA 131
 11: LDA 128
 13: STA 134
 15: LDA 134
 17: ADD 132
 19: JN 31
 21: STA 134
 23: LDA 131
 25: ADD 133
 27: STA 131
 29: JMP 15
 31: HLT

; Dados (endereço: valor)
128: 25
129: 4
133: 1
