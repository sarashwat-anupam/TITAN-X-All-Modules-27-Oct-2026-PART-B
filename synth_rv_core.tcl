# Yosys synthesis script for rv_core_top
read_verilog -Iincludes -sv \
    includes/stdcell_stubs.v \
    common/BUFX4/buf_macros.v \
    common/cdc_sync/cdc_sync.v \
    common/fifo_sync/fifo_sync.v \
    common/fifo_async/fifo_async.v \
    common/reset_sync/reset_sync.v \
    frontend/rv_bpu/rv_bpu.v \
    frontend/rv_fetch/rv_fetch.v \
    frontend/rv_decode/rv_decode.v \
    frontend/rv_icache/rv_icache.v \
    backend/rv_regfile/rv_regfile.v \
    backend/rv_execute/rv_execute.v \
    backend/rv_fpu/rv_fpu.v \
    backend/rv_csr/rv_csr.v \
    backend/rv_mem/rv_mem.v \
    backend/rv_writeback/rv_writeback.v \
    backend/rv_tlb/rv_tlb.v \
    backend/rv_ptw/rv_ptw.v \
    backend/rv_pmp/rv_pmp.v \
    backend/rv_mmu/rv_mmu.v \
    backend/rv_dcache/rv_dcache.v \
    backend/clint/clint.v \
    backend/plic/plic.v \
    backend/rv_debug/rv_debug.v \
    backend/rv_monitor_core/rv_monitor_core.v \
    backend/rv_core_top/rv_core_top.v

hierarchy -check -top rv_core_top
proc
opt
memory
opt
fsm
opt
stat
