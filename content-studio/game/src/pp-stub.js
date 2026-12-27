// N8AO imports `Pass` from the pmndrs "postprocessing" package only for its N8AOPostPass, which this game does not use
// (it uses N8AOPass with three's EffectComposer). This stub keeps that package out of the bundle.
export class Pass { constructor() { this.enabled = true; } }
