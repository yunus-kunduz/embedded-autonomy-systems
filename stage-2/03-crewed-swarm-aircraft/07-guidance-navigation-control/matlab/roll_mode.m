% Project 03 P7 - roll mode reference model (MATLAB/Octave compatible, no toolbox)
tau = 3.023200;
t = 0:0.01:10; y = zeros(size(t)); x = 0;
for k = 2:numel(t)
  dt = t(k) - t(k-1); u = 1;
  x = x + dt * (u - x) / tau;
  y(k) = x;
end
fprintf('roll_mode tau=%.4f s final=%.4f\n', tau, y(end));
