/* Cubic interpolation. Control ordinates stay in order between observed values. */
window.slideMasterMonotoneCurve = function slideMasterMonotoneCurve(points) {
  if (!points.length) return { path: "", segments: [] };
  const slopes = points.slice(1).map(([x,y], i) => {
    const [x0,y0] = points[i];
    if (!(x > x0)) throw new RangeError("Curve observations must increase along x");
    return (y-y0)/(x-x0);
  });
  const tangent = points.map((_, i) => {
    const left = slopes[i-1], right = slopes[i];
    if (left === undefined || right === undefined) return left ?? right ?? 0;
    if (!left || !right || Math.sign(left) !== Math.sign(right)) return 0;
    const harmonic = 2/(1/left+1/right);
    return Math.sign(left)*Math.min(Math.abs(harmonic),1.5*Math.min(Math.abs(left),Math.abs(right)));
  });
  const point = ([x,y]) => `${x.toFixed(3)} ${y.toFixed(3)}`;
  const segments = points.slice(1).map((end,i) => {
    const start = points[i], stride = (end[0]-start[0])/3;
    const handles = [[start[0]+stride,start[1]+stride*tangent[i]],
      [end[0]-stride,end[1]-stride*tangent[i+1]]];
    const command = `C${point(handles[0])} ${point(handles[1])} ${point(end)}`;
    return { start, end, handles, path: `M${point(start)} ${command}`, command };
  });
  return { path: `M${point(points[0])} ${segments.map(s=>s.command).join(" ")}`, segments };
};
