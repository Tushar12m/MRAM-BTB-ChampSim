
/*
 * This file implements a basic Branch Target Buffer (BTB) structure.
 * It uses a set-associative BTB to predict the targets of non-return branches,
 * and it uses a small Return Address Stack (RAS) to predict the target of
 * returns.
 */

#include "ooo_cpu.h"

#define BASIC_BTB_SETS 4096
#define BASIC_BTB_WAYS 4
#define BASIC_BTB_INDIRECT_SIZE 4096
#define BASIC_BTB_RAS_SIZE 64
#define BASIC_BTB_CALL_INSTR_SIZE_TRACKERS 1024

// ============================================================
// MRAM MLC CSM Variable Latency
// CSM = Cell Split Mapping
// Ways 0-7  = SOFT region (low threshold MTJ, fast write)
// Ways 8-15 = HARD region (high threshold MTJ, slow write)
// Latency increases with set size (larger array = longer wires):
//   512  sets: soft=+3, hard=+7
//   1024 sets: soft=+4, hard=+9
//   2048 sets: soft=+5, hard=+11
//   4096 sets: soft=+6, hard=+13
// ============================================================

// runtime latency — set ONCE in initialize_btb(), never reset
uint32_t mlc_soft_latency = 0;
uint32_t mlc_hard_latency = 0;

// simulation-region counters — reset after warmup
uint64_t mlc_soft_penalty_cycles = 0;
uint64_t mlc_hard_penalty_cycles = 0;
uint64_t mlc_soft_writes         = 0;
uint64_t mlc_hard_writes         = 0;

// ways 0 to (MLC_SOFT_BOUNDARY-1) are soft
// ways MLC_SOFT_BOUNDARY to (assoc-1) are hard
#define MLC_SOFT_BOUNDARY 8


struct BTBEntry {
  uint64_t tag;
  uint64_t target_ip;
  uint8_t branch_type;
  uint64_t lru;
};

struct BTB {
        std::vector <std::vector<BTBEntry>> theBTB;
        uint32_t numSets;
        uint32_t assoc;
        uint64_t indexMask;
        uint32_t numIndexBits;

    BTB () {}

    BTB( int32_t Sets, int32_t Assoc )
      : numSets(Sets)
        , assoc(Assoc) {
          //aBTBSize must be a power of 2
          assert( ((Sets - 1) & (Sets)) == 0);
          theBTB.resize(Sets);
          indexMask = Sets - 1;
          numIndexBits = (uint32_t) log2((double)Sets);
        }

    void init_btb (int32_t Sets, int32_t Assoc) {
    	numSets = Sets;
    	assoc = Assoc;
        //aBTBSize must be a power of 2
        assert( ((Sets - 1) & (Sets)) == 0);
        theBTB.resize(Sets);
        indexMask = Sets - 1;
        numIndexBits = (uint32_t) log2((double)Sets);
    }

    int32_t index(uint64_t ip) {
		return ((ip >> 2) & indexMask);
    }

    uint64_t get_tag(uint64_t ip) {
    	//return ip;
        uint64_t addr = ip;
		addr = addr >> 2;
        addr = addr >> numIndexBits;
        /* We use a 16-bit tag.
         * The lower 8-bits stay the same as in the full tag.
         * The upper 8-bits are the folded X-OR of the remaining bits of the full tag.
         */
        uint64_t tag = addr & 0xFF; //Set the lower 8-bits of the tag
        addr = addr >> 8;
        int tagMSBs = 0;
        /*Get the upper 8-bits (folded X-OR)*/
        for (int i = 0; i < 8; i++) {
                tagMSBs = tagMSBs ^ (addr & 0xFF);
                addr = addr >> 8;
        }
        /*Concatenate the lower and upper 8-bits of tag*/
        tag = tag | (tagMSBs << 8);
        return tag;
    }

    BTBEntry *get_BTBentry(uint64_t ip){
        BTBEntry *entry = NULL;

        int idx = index(ip);
        uint64_t tag = get_tag(ip);
        for (uint32_t i = 0; i < theBTB[idx].size(); i++) {
                if (theBTB[idx][i].tag == tag) {
                        return &(theBTB[idx][i]);
                }
        }

        return entry;
    }

    void update_BTB(uint64_t ip, uint8_t b_type, uint64_t target, uint8_t taken, uint64_t lru_counter){
        int idx = index(ip);
        uint64_t tag = get_tag(ip);
        int way = -1;
        for (uint32_t i = 0; i < theBTB[idx].size(); i++) {
                if (theBTB[idx][i].tag == tag) {
                        way = i;
                        break;
                }
        }

        if (way == -1) {
        	if ((target != 0) && taken) {
                BTBEntry entry;
                entry.tag = tag;
                entry.branch_type = b_type;
                entry.target_ip = target;
                entry.lru = lru_counter;

                if (theBTB[idx].size() >= assoc) {
                        // SET FULL: evict LRU (position 0), insert at back
                        theBTB[idx].erase(theBTB[idx].begin());
                        // After evict: size=15. After push_back: size=16.
                        // New entry lands at position assoc-1 = 15 → HARD
                        uint32_t ins = (uint32_t)(assoc - 1);
                        if (is_soft_way(ins)) {
                            mlc_soft_penalty_cycles += mlc_soft_latency;
                            mlc_soft_writes++;
                        } else {
                            mlc_hard_penalty_cycles += mlc_hard_latency;
                            mlc_hard_writes++;
                        }
                } else {
                        // SET HAS ROOM: new entry goes to position = size()
                        // size() before push_back = index of new entry
                        uint32_t ins = (uint32_t)theBTB[idx].size();
                        if (is_soft_way(ins)) {
                            mlc_soft_penalty_cycles += mlc_soft_latency;
                            mlc_soft_writes++;
                        } else {
                            mlc_hard_penalty_cycles += mlc_hard_latency;
                            mlc_hard_writes++;
                        }
                }
                theBTB[idx].push_back(entry);
        	}
        } else {
			BTBEntry entry = theBTB[idx][way];
			entry.branch_type = b_type;
			if (target != 0) {
					entry.target_ip = target;
			}
			entry.lru = lru_counter;

			//Update LRU
			theBTB[idx].erase(theBTB[idx].begin() + way);
			theBTB[idx].push_back(entry);
			// Updated entry moves to MRU = back = position size()-1
			uint32_t upd = (uint32_t)(theBTB[idx].size() - 1);
			if (is_soft_way(upd)) {
			    mlc_soft_penalty_cycles += mlc_soft_latency;
			    mlc_soft_writes++;
			} else {
			    mlc_hard_penalty_cycles += mlc_hard_latency;
			    mlc_hard_writes++;
			}

        }
    }

    // MLC CSM: true if way_idx is in soft region (ways 0-7)
    bool is_soft_way(uint32_t way_idx) {
        return (way_idx < MLC_SOFT_BOUNDARY);
        // MLC_SOFT_BOUNDARY = 8
        // 0,1,2,3,4,5,6,7 → true  → soft latency
        // 8,9,10,11,12,13,14,15 → false → hard latency
    }

    uint64_t get_lru_value(uint64_t ip) {

        int idx = index(ip);
        uint64_t lru_value;
        if (theBTB[idx].size() < assoc) { //All ways are not yet allocated
        	lru_value = 0;
        } else {
        	lru_value = theBTB[idx][0].lru;
            for (uint32_t i = 1; i < theBTB[idx].size(); i++) { //We should never enter here because head should be LRU
                    if (theBTB[idx][i].lru < lru_value) {
                            assert(0);
                    }
            }
        }

        return lru_value;
    }

};

/*BTB BTB_4D(1024, 8);                                   //Storage: (tag:16-bit, branch-type: 2-bit, target-offset: 10-bit) 28*1024*8 = 28KB
BTB BTB_6D(1024, 8);                                   //Storage: (tag:16-bit, branch-type: 2-bit, target-offset: 15-bit) 33*1024*7 = 28.875KB
BTB BTB_8D(1024, 8);                                   //Storage: (tag:16-bit, branch-type: 2-bit, target-offset: 25-bit) 43*1024*8 = 43KB
BTB BTB_12D(512, 8);                                    //Storage: (tag:16-bit, branch-type: 2-bit,   full-target: 64-bit) 82*256*4  = 10.25KB
BTB BTB_18D(512, 8);
BTB BTB_25D(256, 8);
BTB BTB_46D(128, 8);
BTB BTB_Ret(1024, 8);*/

#define NUM_BTB_PARTITIONS 2
BTB btb_partition[NUM_BTB_PARTITIONS];

uint64_t basic_btb_lru_counter[NUM_CPUS];

uint64_t basic_btb_indirect[NUM_CPUS][BASIC_BTB_INDIRECT_SIZE];
uint64_t basic_btb_conditional_history[NUM_CPUS];

uint64_t basic_btb_ras[NUM_CPUS][BASIC_BTB_RAS_SIZE];
int basic_btb_ras_index[NUM_CPUS];
/*
 * The following two variables are used to automatically identify the
 * size of call instructions, in bytes, which tells us the appropriate
 * target for a call's corresponding return.
 * They exist because ChampSim does not model a specific ISA, and
 * different ISAs could use different sizes for call instructions,
 * and even within the same ISA, calls can have different sizes.
 */
uint64_t basic_btb_call_instr_sizes[NUM_CPUS][BASIC_BTB_CALL_INSTR_SIZE_TRACKERS];

uint64_t basic_btb_abs_addr_dist(uint64_t addr1, uint64_t addr2) {
  if(addr1 > addr2) {
    return addr1 - addr2;
  }

  return addr2 - addr1;
}

void push_basic_btb_ras(uint8_t cpu, uint64_t ip) {
  basic_btb_ras_index[cpu]++;
  if (basic_btb_ras_index[cpu] == BASIC_BTB_RAS_SIZE) {
    basic_btb_ras_index[cpu] = 0;
  }

  basic_btb_ras[cpu][basic_btb_ras_index[cpu]] = ip;
}

uint64_t peek_basic_btb_ras(uint8_t cpu) {
  return basic_btb_ras[cpu][basic_btb_ras_index[cpu]];
}

uint64_t pop_basic_btb_ras(uint8_t cpu) {
  uint64_t target = basic_btb_ras[cpu][basic_btb_ras_index[cpu]];
  basic_btb_ras[cpu][basic_btb_ras_index[cpu]] = 0;

  basic_btb_ras_index[cpu]--;
  if (basic_btb_ras_index[cpu] == -1) {
    basic_btb_ras_index[cpu] += BASIC_BTB_RAS_SIZE;
  }

  return target;
}

uint64_t basic_btb_call_size_tracker_hash(uint64_t ip) {
  return (ip & (BASIC_BTB_CALL_INSTR_SIZE_TRACKERS-1));
}

uint64_t basic_btb_get_call_size(uint8_t cpu, uint64_t ip) {
  uint64_t size = basic_btb_call_instr_sizes[cpu][basic_btb_call_size_tracker_hash(ip)];

  return size;
}

int convert_offsetBits_to_partitionID(int num_bits) {
	return 0;
	  if (num_bits == 0) {
		  return 0;
	  } else if (num_bits <= 4) {
		  return 1;
	  } else if (num_bits <= 5) {
		  return 2;
	  } else if (num_bits <= 7) {
		  return 3;
	  } else if (num_bits <= 9) {
		  return 4;
	  } else if (num_bits <= 11) {
		  return 5;
	  } else if (num_bits <= 19) {
		  return 6;
	  } else if (num_bits <= 25) {
		  return 7;
	  } else {
		  return 8;
	  }
	  assert(0);
}

int get_lru_partition(int start_partitionID, uint64_t ip) {
	  int lru_partition = start_partitionID;
	  uint64_t lru_value = btb_partition[start_partitionID].get_lru_value(ip);
	  for (int i = start_partitionID + 1; i < NUM_BTB_PARTITIONS; i++) {
		uint64_t partition_lru_value = btb_partition[i].get_lru_value(ip);
	    if (partition_lru_value < lru_value) {
	      lru_partition = i;
	      lru_value = partition_lru_value;
	    }
	  }
	  return lru_partition;
}


void print_mlc_varlatency_report() {
    uint64_t total_pen = mlc_soft_penalty_cycles + mlc_hard_penalty_cycles;
    uint64_t total_w   = mlc_soft_writes + mlc_hard_writes;
    std::cout << "\n[MLC-VAR] ===== MRAM MLC CSM Full Report =====" << std::endl;
    std::cout << "[MLC-VAR] Sets: " << btb_partition[0].numSets
              << "  Soft latency: +" << mlc_soft_latency
              << "  Hard latency: +" << mlc_hard_latency << std::endl;
    std::cout << "[MLC-VAR] SOFT region (ways 0-7):" << std::endl;
    std::cout << "[MLC-VAR]   Writes:          " << mlc_soft_writes << std::endl;
    std::cout << "[MLC-VAR]   Penalty cycles:  " << mlc_soft_penalty_cycles << std::endl;
    uint64_t exp_s = (uint64_t)mlc_soft_writes * mlc_soft_latency;
    std::cout << "[MLC-VAR]   Expected:        " << exp_s << std::endl;
    std::cout << "[MLC-VAR]   Soft verify:     "
              << (exp_s == mlc_soft_penalty_cycles ? "CORRECT" : "MISMATCH") << std::endl;
    std::cout << "[MLC-VAR] HARD region (ways 8-15):" << std::endl;
    std::cout << "[MLC-VAR]   Writes:          " << mlc_hard_writes << std::endl;
    std::cout << "[MLC-VAR]   Penalty cycles:  " << mlc_hard_penalty_cycles << std::endl;
    uint64_t exp_h = (uint64_t)mlc_hard_writes * mlc_hard_latency;
    std::cout << "[MLC-VAR]   Expected:        " << exp_h << std::endl;
    std::cout << "[MLC-VAR]   Hard verify:     "
              << (exp_h == mlc_hard_penalty_cycles ? "CORRECT" : "MISMATCH") << std::endl;
    std::cout << "[MLC-VAR] Total writes:      " << total_w << std::endl;
    std::cout << "[MLC-VAR] Total penalty:     " << total_pen << std::endl;
    bool ok = (exp_s == mlc_soft_penalty_cycles) && (exp_h == mlc_hard_penalty_cycles);
    std::cout << "[MLC-VAR] OVERALL:           " << (ok ? "CORRECT" : "MISMATCH") << std::endl;
    std::cout << "[MLC-VAR] =============================================" << std::endl;
}

void O3_CPU::initialize_btb() {
  std::cout << "Basic BTB sets: " << BASIC_BTB_SETS
            << " ways: " << BASIC_BTB_WAYS
            << " indirect buffer size: " << BASIC_BTB_INDIRECT_SIZE
            << " RAS size: " << BASIC_BTB_RAS_SIZE << std::endl;

  for (uint32_t i = 0; i < BASIC_BTB_RAS_SIZE; i++) {
    basic_btb_ras[cpu][i] = 0;
  }
  basic_btb_ras_index[cpu] = 0;
  for (uint32_t i=0; i<BASIC_BTB_CALL_INSTR_SIZE_TRACKERS; i++) {
    basic_btb_call_instr_sizes[cpu][i] = 4;
  }

  basic_btb_lru_counter[cpu] = 0;

  btb_partition[0].init_btb(4096, 16);
  btb_partition[1].init_btb(64, 1);

  // Set MLC latencies based on actual configured set count
  // MUST be after init_btb() so numSets is already populated
  uint32_t mlc_sets = btb_partition[0].numSets;
  if      (mlc_sets <= 512)  { mlc_soft_latency = 3;  mlc_hard_latency = 7;  }
  else if (mlc_sets <= 1024) { mlc_soft_latency = 4;  mlc_hard_latency = 9;  }
  else if (mlc_sets <= 2048) { mlc_soft_latency = 5;  mlc_hard_latency = 11; }
  else                       { mlc_soft_latency = 6;  mlc_hard_latency = 13; }
  // Print config immediately so result file shows this from the start
  std::cout << "[MLC-VAR] Configured sets:  " << mlc_sets << std::endl;
  std::cout << "[MLC-VAR] Soft latency:     +" << mlc_soft_latency
            << " cycles (ways 0-7)" << std::endl;
  std::cout << "[MLC-VAR] Hard latency:     +" << mlc_hard_latency
            << " cycles (ways 8-15)" << std::endl;
  std::cout << "[MLC-VAR] Total ways:       16 (8 soft + 8 hard)" << std::endl;
  //btb_partition[2].init_btb(256, 1);
  //btb_partition[3].init_btb(256, 1);
  //btb_partition[4].init_btb(256, 1);
  //btb_partition[5].init_btb(256, 1);
  //btb_partition[6].init_btb(256, 1);
  //btb_partition[7].init_btb(256, 1);
  //btb_partition[8].init_btb(64, 1);
}

BTB_outcome O3_CPU::btb_prediction(uint64_t ip, uint8_t branch_type) {
	BTBEntry *btb_entry;

  for (int i = 0; i < NUM_BTB_PARTITIONS; i++) {
	  btb_entry = btb_partition[i].get_BTBentry(ip);
	  if (btb_entry) {
		  break;
	  }
  }

  if (btb_entry == NULL) {
    // no prediction for this IP
      if (branch_type == BRANCH_DIRECT_CALL || branch_type == BRANCH_INDIRECT_CALL) {
	  push_basic_btb_ras(cpu, ip);
      }
      BTB_outcome outcome = {0, BRANCH_CONDITIONAL, 2/*To indicate that it was a BTB miss*/};
      	  return outcome;
      //return std::make_pair(0, 0);
  }

  branch_type = NOT_BRANCH;
  branch_type = btb_entry->branch_type;

  //uint8_t always_taken = false;
  //if (branch_type != BRANCH_CONDITIONAL) {
    //always_taken = true;
  //}

  if ((branch_type == BRANCH_DIRECT_CALL) ||
      (branch_type == BRANCH_INDIRECT_CALL)) {
    // add something to the RAS
    push_basic_btb_ras(cpu, ip);
  }

  if (branch_type == BRANCH_RETURN) {
    // peek at the top of the RAS
    uint64_t target = peek_basic_btb_ras(cpu);
    // and adjust for the size of the call instr
    target += basic_btb_get_call_size(cpu, target);

    BTB_outcome outcome = {target, BRANCH_RETURN, 0};
    return outcome;
    //return std::make_pair(target, always_taken);
  } /*else if ((branch_type == BRANCH_INDIRECT) ||
             (branch_type == BRANCH_INDIRECT_CALL)) {
    return std::make_pair(basic_btb_indirect[cpu][basic_btb_indirect_hash(cpu, ip)], always_taken);
  } */else {
    // use BTB for all other branches + direct calls

    BTB_outcome outcome = {btb_entry->target_ip, branch_type, 0};
    return outcome;
    //return std::make_pair(btb_entry->target_ip, always_taken);
  }

  assert(0);
  //return std::make_pair(0, always_taken);
}

void O3_CPU::update_btb(uint64_t ip, uint64_t branch_target, uint8_t taken,
                        uint8_t branch_type) {
  // updates for indirect branches
  /*if ((branch_type == BRANCH_INDIRECT) ||
      (branch_type == BRANCH_INDIRECT_CALL)) {
    basic_btb_indirect[cpu][basic_btb_indirect_hash(cpu, ip)] = branch_target;
  }
  if (branch_type == BRANCH_CONDITIONAL) {
    basic_btb_conditional_history[cpu] <<= 1;
    if (taken) {
      basic_btb_conditional_history[cpu] |= 1;
    }
  }*/

  if (branch_type == BRANCH_RETURN) {
    // recalibrate call-return offset
    // if our return prediction got us into the right ball park, but not the
    // exactly correct byte target, then adjust our call instr size tracker
    uint64_t call_ip = pop_basic_btb_ras(cpu);
    uint64_t estimated_call_instr_size = basic_btb_abs_addr_dist(call_ip, branch_target);
    if (estimated_call_instr_size <= 10) {
      basic_btb_call_instr_sizes[cpu][basic_btb_call_size_tracker_hash(call_ip)] = estimated_call_instr_size;
    }
  } 

  BTBEntry *btb_entry;
  int partitionID = -1;
  for (int i = 0; i < NUM_BTB_PARTITIONS; i++) {
	  btb_entry = btb_partition[i].get_BTBentry(ip);
	  if (btb_entry) {
		  partitionID = i;
		  break;
	  }
  }

  if (btb_entry == NULL) {

	  BTB_writes++;

	  int num_bits;
	  if (branch_type == BRANCH_RETURN) {
		  num_bits = 0;
	  } else {
		  uint64_t diff_bits = (branch_target >> 2) ^ (ip >> 2);
		  num_bits = 0;
		  while (diff_bits != 0) {
			  diff_bits = diff_bits >> 1;
			  num_bits++;
		  }
	  }
	  assert(num_bits >= 0 && num_bits < 66);

	  int smallest_offset_partition_id = convert_offsetBits_to_partitionID(num_bits);

	  int partition = get_lru_partition(smallest_offset_partition_id, ip);
	  assert(partition < NUM_BTB_PARTITIONS);

	  btb_partition[partition].update_BTB(ip, branch_type, branch_target, taken, basic_btb_lru_counter[cpu]);
	  basic_btb_lru_counter[cpu]++;


  } else {
	    // update an existing entry
	  assert(partitionID != -1);
	  btb_partition[partitionID].update_BTB(ip, branch_type, branch_target, taken, basic_btb_lru_counter[cpu]);
	  basic_btb_lru_counter[cpu]++;
  }
  
}
