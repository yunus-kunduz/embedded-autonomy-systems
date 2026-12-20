% Project 03 P7 - short-period reference model (MATLAB/Octave compatible, no toolbox)
wn = 4.059100;
zeta = 11.771600;
t = 0:0.01:2; y = zeros(size(t)); x1 = 0; x2 = 0;
for k = 2:numel(t)
  dt = t(k) - t(k-1); u = 1;
  x2 = x2 + dt * (wn^2 * (u - x1) - 2*zeta*wn*x2);
  x1 = x1 + dt * x2;
  y(k) = x1;
end
if zeta < 1
  overshoot = exp(-pi*zeta/sqrt(1-zeta^2));
else
  overshoot = 0;
end
fprintf('short_period wn=%.4f rad/s zeta=%.4f overshoot=%.4f peak=%.4f\n', wn, zeta, overshoot, max(y));
