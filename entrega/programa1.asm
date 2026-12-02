; Programa do Neander (endereço: instrução)
; ---
  0: LDA 137
  2: STA 135
  4: LDA 128
  6: JZ 10
  8: JMP 16
 10: LDA 135
 12: ADD 136
 14: STA 135
 16: LDA 129
 18: JZ 22
 20: JMP 28
 22: LDA 135
 24: ADD 136
 26: STA 135
 28: LDA 130
 30: JZ 34
 32: JMP 40
 34: LDA 135
 36: ADD 136
 38: STA 135
 40: HLT

; Dados (endereço: valor)
129: 7
136: 1
