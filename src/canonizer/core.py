import lief
from capstone import *
import re
import hashlib
import networkx as nx

class InstructionCanonizer:
    def __init__(self, arch=CS_ARCH_X86, mode=CS_MODE_64):
        self.md = Cs(arch, mode)
        self.md.detail = True

    def canonize_operand(self, op_str):
        # Normalize registers (e.g., EAX, RAX -> REG)
        # Normalize immediates (e.g., 0x5, 123 -> IMM)
        # Normalize memory addresses (e.g., [rax+0x10] -> [REG+IMM])
        
        # Regex for registers (common x86/x64)
        reg_pattern = r'\b([er][a-d]x|[er][sb]p|[er][sd]i|[er]ip|r[8-9][dbw]?|r1[0-5][dbw]?|[abcd][lh])\b'
        # Regex for hex/decimal immediates
        imm_pattern = r'\b(0x[0-9a-fA-F]+|[0-9]+)\b'
        
        op_str = re.sub(reg_pattern, 'REG', op_str, flags=re.IGNORECASE)
        op_str = re.sub(imm_pattern, 'IMM', op_str)
        return op_str

    def get_basic_blocks(self, code, base_address):
        """
        Groups instructions into basic blocks and identifies their boundaries.
        """
        blocks = {}
        current_block = []
        block_start = base_address
        
        # We use a list to handle disassembly to easily look ahead/back if needed
        instrs = list(self.md.disasm(code, base_address))
        
        for i, instr in enumerate(instrs):
            canon_op = self.canonize_operand(instr.op_str)
            canon_instr = f"{instr.mnemonic.upper()} {canon_op}".strip()
            
            current_block.append({
                'address': instr.address,
                'mnemonic': instr.mnemonic,
                'op_str': instr.op_str,
                'canon_instr': canon_instr,
                'groups': instr.groups,
                'size': instr.size
            })

            # End of block conditions:
            # 1. Current instruction is a jump, call, or return
            # 2. Next instruction is a target of a jump (handled in CFG construction)
            is_branch = any(g in instr.groups for g in [CS_GRP_JUMP, CS_GRP_CALL, CS_GRP_RET])
            
            if is_branch:
                blocks[block_start] = current_block
                current_block = []
                if i + 1 < len(instrs):
                    block_start = instrs[i+1].address
        
        if current_block:
            blocks[block_start] = current_block
            
        return blocks

    def build_cfg(self, blocks):
        """
        Constructs a Control Flow Graph (CFG) from basic blocks.
        """
        cfg = nx.DiGraph()
        block_addresses = sorted(blocks.keys())
        
        for addr, block in blocks.items():
            cfg.add_node(addr, instructions=[i['canon_instr'] for i in block])
            last_instr = block[-1]
            
            # Identify potential edges
            # 1. Fall-through edge
            if not last_instr['mnemonic'].startswith('jmp') and not last_instr['mnemonic'] == 'ret':
                next_addr = last_instr['address'] + last_instr['size']
                if next_addr in blocks:
                    cfg.add_edge(addr, next_addr, type='fallthrough')
            
            # 2. Jump/Branch edge
            if CS_GRP_JUMP in last_instr['groups']:
                # Attempt to parse jump target from op_str (simple hex parsing for now)
                try:
                    target_match = re.search(r'0x[0-9a-fA-F]+', last_instr['op_str'])
                    if target_match:
                        target_addr = int(target_match.group(0), 16)
                        if target_addr in blocks:
                            cfg.add_edge(addr, target_addr, type='jump')
                except ValueError:
                    pass # Indirect jumps are harder to resolve statically
                    
        return cfg

    def process_binary(self, file_path):
        binary = lief.parse(file_path)
        if not binary:
            return None

        all_cfgs = []
        for section in binary.sections:
            is_executable = False
            if isinstance(binary, lief.PE.Binary):
                if section.has_characteristic(lief.PE.Section.CHARACTERISTICS.MEM_EXECUTE):
                    is_executable = True
            elif isinstance(binary, lief.ELF.Binary):
                if lief.ELF.Section.FLAGS.EXECINSTR in section.flags_list:
                    is_executable = True
            
            if is_executable:
                code = bytes(section.content)
                address = section.virtual_address
                blocks = self.get_basic_blocks(code, address)
                cfg = self.build_cfg(blocks)
                all_cfgs.append(cfg)
        
        return all_cfgs

    @staticmethod
    def get_gene_hash(instr_sequence):
        return hashlib.sha256(" ".join(instr_sequence).encode()).hexdigest()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        canonizer = InstructionCanonizer()
        cfgs = canonizer.process_binary(sys.argv[1])
        for i, cfg in enumerate(cfgs):
            print(f"CFG {i}: Nodes={cfg.number_of_nodes()}, Edges={cfg.number_of_edges()}")
            if cfg.number_of_nodes() > 0:
                first_node = list(cfg.nodes())[0]
                print(f"  Sample node {hex(first_node)} instructions: {cfg.nodes[first_node]['instructions'][:3]}")
