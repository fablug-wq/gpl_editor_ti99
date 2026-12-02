// js99er "card" for ti99-headless: turns on GRAM (writable cartridge GROM,
// as FinalGROM 99 does for an image with 'G' at offset 3) and reads the
// cartridge GROM directly, without moving the GROM address.
module.exports = function attach(ti, options) {
    ti.settings.setGRAMEnabled(true);
    return {
        command(args) {
            const cart = ti.getMemory().cartridge;
            const g = cart && cart.gromBases && cart.gromBases[0];
            if (!g) return null;
            if (args.op === 'read') {
                const out = [];
                for (let i = 0; i < args.n; i++) out.push(g.getByte(args.addr + i));
                return out;
            }
            if (args.op === 'gpc') {       // the GROM address: about where GPL runs
                return ti.getMemory().getGROM().getAddress();
            }
            if (args.op === 'write') {
                args.data.forEach((b, i) => g.setByte(args.addr + i, b));
                return true;
            }
            return null;
        },
        close() {}
    };
};
