# Hardware

![Esquema elétrico](../docs/imagens/esquema.png)

O esquema está em [kicad/](kicad/). Abra `calorimetria.kicad_pro` no KiCad 8 ou mais novo, ou veja o [PDF](kicad/esquematico_calorimetria.pdf).

> [!NOTE]
> O esquema indica uma resistência de cerca de 8,8 Ω. A resistência de chuveiro que usamos tem, medida, **cerca de 13,8 Ω**, o que dá ≈ 1,7 A e 37 a 41 W em 24 V. Qualquer valor entre 8 e 15 Ω funciona com a fonte de 4 A. Só confira se a corrente (24 V ÷ R) fica abaixo de 4 A.

## Ligações no Arduino UNO

| Componente | Pino do componente | Arduino |
|---|---|---|
| INA219 | VCC / GND | 5V / GND |
| | SDA / SCL | **A4 / A5** |
| DS18B20 do fluido e DS18B20 do ambiente | VDD (vermelho) / GND (preto) | 5V / GND |
| | DQ (amarelo), os dois juntos | **D2** |
| Resistor de pull-up de 4,7 kΩ | entre DQ e VDD | entre D2 e 5V |
| Módulo relé | VCC / GND | 5V / GND |
| | IN | **D7** (liga em LOW) |

O Arduino é alimentado pelo cabo USB do computador, que também leva os dados.

## Caminho da potência (24 V)

```
Fonte + ──► fusível 4 A ──┬──► relé COM ──► relé NA ──► INA219 VIN+ ──► VIN− ──► resistência ──► Fonte −
                          │
                          └──► LM2596 (ajustado em 5 V) ──► motor TT do agitador
```

O LM2596 é ligado **depois do fusível e antes do INA219**. Assim, a corrente do motor não entra na medida e o INA219 mede só a potência dissipada na resistência.

## Montagem

1. **Ajuste o LM2596 em 5 V antes de ligar o motor.** Gire o trimpot e confira com um multímetro.
2. **Teste cada peça com o [firmware de teste](../firmware/teste_componentes/teste_componentes.ino).** Comece pelos sensores, depois o INA219 e o relé. Teste a resistência por último, já dentro da água.
3. **Monte o pote.** A resistência em espiral fica no centro do pote, **totalmente submersa** e sem encostar nas paredes. O sensor do fluido fica a 2 ou 3 cm da resistência.
4. **Coloque o sensor de ambiente fora da caixa, no ar da sala.** Dentro da caixa ele mede o ar aquecido e a correção da perda de calor fica errada.
5. **Feche a montagem.** O pote vai dentro da caixa de isopor, de 27 × 17,5 × 16 cm. O motor do agitador fica em cima da tampa, num suporte impresso em 3D, e gira uma haste com uma hélice de 4 pás.
6. **Monte a caixa lateral.** Ela é impressa em 3D, fica presa na lateral da caixa de isopor e guarda o porta-fusível e a entrada da fonte.

![Interior do calorímetro](../docs/imagens/interior.jpg)

## Peças impressas em 3D

Os arquivos ainda vão ser publicados em [3d/](3d/README.md).
