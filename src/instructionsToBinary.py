import os

# Conversion registre -> binaire
def registresToBinary(reg):
    table = {
        "R0": "000", "R1": "001", "R2": "010", "R3": "011",
        "R4": "100", "R5": "101", "R6": "110", "R7": "111"
    }
    if reg not in table:
        raise Exception(f"Erreur lors de la lecture du registre {reg} : registre inexistant !")
    return table[reg]

# Sign-extend two's complement
def sext(x, offset):
    if isinstance(x, str):
        x = int(x, 0)
    if x < 0:
        x = (1 << offset) + x
    return format(x & ((1 << offset) - 1), f"0{offset}b")

# Instructions sans argument
def instructionSansArgument(instr):
    if instr == "NOP":       return "0000000000000000"
    elif instr == "RET":     return "1100000111000000"
    elif instr == "RTI":     return "1000000000000000"
    elif instr == "HALT":    return "1111000000100101"
    else:
        raise Exception(f"Instruction inconnue sans argument : {instr}")

# Instructions à un argument (BR*, JSR, etc.)
def instructionUnArgument(tab, map_label, ligne):
    instr, arg = tab

    # --- Gestion de tous les BR* ---
    if instr.startswith("BR"):
        # 1) Flags NZP dynamiques
        flags = instr[2:] if len(instr) > 2 else "nzp"
        for c in flags:
            if c not in "nzp":
                raise Exception(f"Flag invalide pour {instr} : {c}")
        cond_bits = "".join('1' if c in flags else '0' for c in "nzp")

        # 2) Debug adresses
        print(f"[DEBUG {instr}] current_addr={ligne}, next_pc={ligne+1}, target={map_label[arg]}")

        # 3) Calcul offset par rapport au PC+1
        raw_offset = map_label[arg] - (ligne + 1)

        # 4) Contrôle de plage 9 bits signés (-256..+255)
        if raw_offset < -256 or raw_offset > 255:
            raise Exception(f"Offset hors plage pour {instr} vers {arg} : {raw_offset}")

        # 5) Conversion en binaire 9 bits
        offset = sext(raw_offset, 9)

        return "0000" + cond_bits + offset

    # JMP / JSR / JSRR / TRAP inchangés, en ajustant aussi JSR pour PC+1
    elif instr == "JMP":
        return "1100000" + registresToBinary(arg) + "000000"

    elif instr == "JSR":
        print(f"[DEBUG JSR] current_addr={ligne}, next_pc={ligne+1}, target={map_label[arg]}")
        raw_offset = map_label[arg] - (ligne + 1)
        if raw_offset < -1024 or raw_offset > 1023:
            raise Exception(f"Offset hors plage pour JSR vers {arg} : {raw_offset}")
        offset = sext(raw_offset, 11)
        return "01001" + offset

    elif instr == "JSRR":
        return "0100000" + registresToBinary(arg) + "000000"

    elif instr == "TRAP":
        return "11110000" + format(int(arg, 0), "08b")

    else:
        raise Exception(f"Instruction inconnue à un argument : {instr}")

# Instructions à deux arguments (LEA, LD, ST, LDI, STI, NOT)
def instructionDeuxArguments(tab, map_label=None, ligne=None):
    instr, dr, arg = tab
    if instr == "NOT":
        return "1001" + registresToBinary(dr) + registresToBinary(arg) + "11111"

    elif instr in ["LEA", "LD", "ST", "LDI", "STI"]:
        opcode = {"LEA": "1110", "LD": "0010", "ST": "0011", "LDI": "1010", "STI": "1011"}[instr]
        if isinstance(arg, str) and arg in map_label:
            raw_offset = map_label[arg] - (ligne + 1)
            print(f"[DEBUG {instr}] current_addr={ligne}, next_pc={ligne+1}, target={map_label[arg]}")
            if raw_offset < -256 or raw_offset > 255:
                raise Exception(f"Offset hors plage pour {instr} vers {arg} : {raw_offset}")
            offset = sext(raw_offset, 9)
        else:
            imm = int(arg, 0)
            offset = sext(imm, 9)
        return opcode + registresToBinary(dr) + offset

    else:
        raise Exception(f"Instruction inconnue à deux arguments : {instr}")

# Instructions à trois arguments (ADD, AND, LDR, STR)
def instructionTroisArguments(tab):
    instr, dr, sr1, sr2_imm = tab
    if instr in ["ADD", "AND"]:
        opcode = "0001" if instr == "ADD" else "0101"
        bin_dr  = registresToBinary(dr)
        bin_sr1 = registresToBinary(sr1)
        if sr2_imm.startswith("R"):
            bin_sr2 = "000" + registresToBinary(sr2_imm)
        else:
            imm = int(sr2_imm, 0)
            if imm < -16 or imm > 15:
                raise Exception(f"Valeur immédiate hors intervalle : {imm} !")
            bin_sr2 = "1" + sext(imm, 5)
        return opcode + bin_dr + bin_sr1 + bin_sr2

    elif instr in ["LDR", "STR"]:
        opcode = "0110" if instr == "LDR" else "0111"
        return opcode + registresToBinary(dr) + registresToBinary(sr1) + sext(sr2_imm, 6)

    else:
        raise Exception(f"Instruction inconnue à trois arguments : {instr}")


def assemblyToTab(fic):
    instructions_bin = []
    instructions_ass = []
    label_map = {}

    # Lecture du fichier
    with open(fic, 'r') as f:
        lines = f.readlines()

    # Détection de l'origine
    origin = 0
    for line in lines:
        code = line.strip().split(';')[0]
        if code.upper().startswith('.ORIG'):
            origin = int(code.split()[1], 0)
            break

    # 1ère passe: collecte des labels
    current_addr = origin
    for line in lines:
        code = line.strip().split(';')[0]
        if not code: continue
        if ':' in code:
            label, *rest = code.split(':', 1)
            label_map[label.strip()] = current_addr
            if rest and rest[0].strip():
                current_addr += 1
        else:
            current_addr += 1

    print("=== Labels et adresses ===")
    print(label_map)

    # 2ème passe: traduction
    current_addr = origin
    for raw_line in lines:
        code = raw_line.strip().split(';')[0]
        if raw_line.strip():
            instructions_ass.append(raw_line.rstrip())
        if not code: continue
        if ':' in code:
            parts = code.split(':', 1)
            code = parts[1].strip() or ''
            if not code: continue
        parts = code.replace(',', ' ').split()
        instr = parts[0].upper()
        args = parts[1:]

        try:
            if instr not in ['.END', '.ORIG']:
                if len(parts) == 1:
                    binary = instructionSansArgument(instr)
                elif len(parts) == 2:
                    binary = instructionUnArgument([instr] + args, label_map, current_addr)
                elif len(parts) == 3:
                    binary = instructionDeuxArguments([instr] + args, label_map, current_addr)
                elif len(parts) == 4:
                    binary = instructionTroisArguments([instr] + args)
                else:
                    raise Exception("Trop d'arguments !")

                instructions_bin.append(int(binary, 2))
                current_addr += 1
        except Exception as e:
            raise Exception(f"Ligne {current_addr - origin + 1}: {code} -> {e}")

    return instructions_bin, instructions_ass

# Lecture binaire

def binaryToTab(fic):
    instructions = []
    with open(fic, "rb") as f:
        while chunk := f.read(2):
            instructions.append(format(int.from_bytes(chunk, "big"), "016b"))
    return instructions

# Wrapper de sélection

def instructionsToTab(fic):
    _, ext = os.path.splitext(fic)
    if ext.lower() == ".mem":
        return binaryToTab(fic)
    elif ext.lower() == ".asm":
        return assemblyToTab(fic)
    else:
        raise Exception("Erreur : Mauvais format de fichier !")

# Point d'entrée

if __name__ == "__main__":
    fic = "../test.asm"
    try:
        tab1, tab2 = instructionsToTab(fic)
        print("Instructions binaires générées :")
        for i, inst in enumerate(tab1):
            print(f"{i:04}: {hex(inst)}")
        for i, inst in enumerate(tab2):
            print(f"{i:04} : {inst}")
    except Exception as e:
        print(f"Erreur : {e}")
