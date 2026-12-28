// The paths are already short. Moving them out of their half-size groups, as SVGO does by default, would make the files larger.
export default {
  multipass: true,
  plugins: [{ name: 'preset-default', params: { overrides: { convertPathData: { applyTransforms: false, floatPrecision: 1 }, convertTransform: false, moveElemsAttrsToGroup: false, collapseGroups: false } } }],
};
