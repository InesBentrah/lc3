import os

# Conversion registre en binaire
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
    if instr == "NOP":    return "0000000000000000"
    if instr == "RET":    return "1100000111000000"
    if instr == "RTI":    return "1000000000000000"
    if instr == "HALT":   return "1111000000100101"
    raise Exception(f"Instruction inconnue sans argument : {instr}")

# Instructions à un argument (BR*, JSR, etc.)
def instructionUnArgument(tab, map_label, ligne, addr_to_line):
    instr, arg = tab

    if instr.upper().startswith("BR"):
        # on extrait les drapeaux après "BR" et on passe en minuscules
        raw_flags = instr[2:]
        flags = raw_flags.lower() if raw_flags else "nzp"
        # validation
        for c in flags:
            if c not in "nzp":
                raise Exception(f"Flag invalide pour {instr} : {c}")
        # construction des bits nzp
        cond_bits = "".join('1' if c in flags else '0' for c in "nzp")
        raw_offset = map_label[arg] - (ligne + 1)
        if raw_offset < -256 or raw_offset > 255:
            raise Exception(f"Offset hors plage pour {instr} vers {arg} : {raw_offset}")
        offset = sext(raw_offset, 9)
        return "0000" + cond_bits + offset

    if instr == "JMP":
        return "1100000" + registresToBinary(arg) + "000000"

    if instr == "JSR":
        raw_offset = map_label[arg] - (ligne + 1)
        if raw_offset < -1024 or raw_offset > 1023:
            raise Exception(f"Offset hors plage pour JSR vers {arg} : {raw_offset}")
        offset = sext(raw_offset, 11)
        return "01001" + offset

    if instr == "JSRR":
        return "0100000" + registresToBinary(arg) + "000000"

    if instr == "TRAP":
        # on enlève un éventuel '#' pour pouvoir convertir en int
        code = arg.strip()
        if code.startswith('#'):
            code = code[1:]
        trapvect = int(code, 0)
        if trapvect < 0 or trapvect > 0xFF:
            raise Exception(f"Vecteur TRAP invalide : {trapvect}")
        return "11110000" + format(trapvect, "08b")

    if instr == ".FILL":
        code = arg.strip()
        if code.startswith('#'):
            code = code[1:]
        val = int(code, 0)
        return f"{val & 0xFFFF:016b}"

    if instr == ".STRINGZ":
        raise Exception(".STRINGZ ne doit pas être géré ici")

    raise Exception(f"Instruction inconnue à un argument : {instr}")

# Instructions à deux arguments (LEA, LD, ST, LDI, STI, NOT)
def instructionDeuxArguments(tab, map_label, ligne):
    instr, dr, arg = tab
    if instr == "NOT":
        return "1001" + registresToBinary(dr) + registresToBinary(arg) + "111111"

    if instr in ["LEA", "LD", "ST", "LDI", "STI"]:
        opcode = {"LEA": "1110", "LD": "0010", "ST": "0011",
                  "LDI": "1010", "STI": "1011"}[instr]
        if arg in map_label:
            raw_offset = map_label[arg] - (ligne + 1)
            if raw_offset < -256 or raw_offset > 255:
                raise Exception(f"Offset hors plage pour {instr} vers {arg} : {raw_offset}")
            offset = sext(raw_offset, 9)
        else:
            code = arg.strip()
            if code.startswith('#'):
                code = code[1:]
            imm = int(code, 0)
            offset = sext(imm, 9)
        return opcode + registresToBinary(dr) + offset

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

    if instr in ["LDR", "STR"]:
        opcode = "0110" if instr == "LDR" else "0111"
        return opcode + registresToBinary(dr) + registresToBinary(sr1) + sext(sr2_imm, 6)

    raise Exception(f"Instruction inconnue à trois arguments : {instr}")


def assemblyToTab(fic):
    instructions_bin   = []
    instructions_ass   = []
    label_map         = {}
    addr_to_line      = {}

    lines = open(fic, 'r').read().splitlines()
    # trouver l'origin
    origin = 0
    for l in lines:
        code = l.strip().split(';')[0]
        if code.upper().startswith('.ORIG'):
            origin = int(code.split()[1], 0)
            break

    # 1ère passe : labels et adresses
    addr = origin
    for raw in lines:
        code = raw.strip().split(';')[0]
        if not code:
            continue
        if ':' in code:
            label, rest = code.split(':',1)
            label_map[label.strip()] = addr
            code = rest.strip()
            if not code:
                continue
        # directives
        if code.upper().startswith('.STRINGZ'):
            s = code.split(None, 1)[1].strip().strip('"')
            addr += len(s) + 1
        elif code.upper().startswith('.BLKW'):
            n = int(code.split()[1], 0)
            addr += n
        else:
            addr += 1

    # 2nde passe : traduction et table adresse→ligne
    addr = origin
    for raw in lines:
        code = raw.strip().split(';')[0]
        if not raw.strip():
            continue

        # associer cette adresse à la ligne brute
        addr_to_line[addr] = raw.rstrip()
        instructions_ass.append(raw.rstrip())

        if ':' in code:
            _, code = code.split(':',1)
            code = code.strip()
            if not code:
                continue

        parts = code.replace(',', ' ').split()
        instr = parts[0].upper()
        args  = parts[1:]

        if instr == '.END':
            break
        if instr == '.ORIG':
            # ne pas générer de mot
            continue

        if instr == '.BLKW':
            count = int(args[0], 0)
            for _ in range(count):
                instructions_bin.append(0)          # mot 0x0000
                addr += 1
            instructions_ass.append(raw.rstrip())   # on peut aussi ajouter la ligne
            continue

        # dispatcher selon nombre d'arguments
        if len(parts) == 1:
            binstr = instructionSansArgument(instr)
        elif len(parts) == 2:
            binstr = instructionUnArgument([instr]+args, label_map, addr, addr_to_line)
        elif len(parts) == 3:
            binstr = instructionDeuxArguments([instr]+args, label_map, addr)
        elif len(parts) == 4:
            binstr = instructionTroisArguments([instr]+args)
        else:
            raise Exception(f"Trop d'arguments à la ligne '{raw}'")

        instructions_bin.append(int(binstr, 2))
        addr += 1

    return instructions_bin, instructions_ass, addr_to_line

def binaryToTab(fic):
    instructions = []
    with open(fic, "rb") as f:
        while chunk := f.read(2):
            instructions.append(format(int.from_bytes(chunk, "big"), "016b"))
    return instructions, None, None

def instructionsToTab(fic):
    _, ext = os.path.splitext(fic)
    if ext.lower() == ".mem":
        return binaryToTab(fic)
    if ext.lower() == ".asm":
        return assemblyToTab(fic)
    raise Exception("Erreur : Mauvais format de fichier !")


if __name__ == "__main__":
    fic = "../test.asm"
    try:
        tab_bin, tab_ass, addr_to_line = instructionsToTab(fic)
        print("Instructions binaires générées :")
        for i, inst in enumerate(tab_bin):
            print(f"{i:04}: {hex(inst)}")
        print("\nInstructions assembleur :")
        for i, inst in enumerate(tab_ass):
            print(f"{i:04}: {inst}")
        print("\nAdresse → ligne source :")
        for addr in sorted(addr_to_line):
            print(f"0x{addr:04X}: {addr_to_line[addr]}")
    except Exception as e:
        print(f"Erreur : {e}")
