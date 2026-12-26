% Optional MATLAB check. Run from the study directory. No toolboxes required.
L = readtable(fullfile('results','loads.csv'));
p = L.kW_rating .* L.load_fraction ./ L.efficiency;
q = p .* tan(acos(L.power_factor));
S = complex(p,q);
duty = abs(sum(S .* L.operating));
growth = duty * 1.30;
overlap = abs(sum(S));
assert(abs(duty - 393.070847555492) < 1e-6)
assert(abs(growth - 510.9921018221396) < 1e-6)
assert(abs(overlap - 554.55401524468) < 1e-6)
fprintf('Demand in kVA. Duty %.2f, growth %.2f, overlap %.2f\n',duty,growth,overlap)
