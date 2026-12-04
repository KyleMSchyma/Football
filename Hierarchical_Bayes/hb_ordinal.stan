// Hierarchical Bayesian ordinal (cumulative logit) tier model, all four positions in one fit.
// y = 1 (no tier) .. 4 (top tier). Each input k has a SHARED effect mu[k] (the "league-wide" effect) and each position's
// effect is beta[p,k] = mu[k] + tau[k] * z[p,k]: tau[k] is learned from the data and says how far positions really
// differ on that input. Small tau = positions borrow almost fully from each other; large tau = each position mostly
// uses its own data. This is Buhlmann credibility for model coefficients, with the credibility weight estimated.
// one_tau = 1 replaces the per-input spreads with ONE learned spread for all inputs (version 2, after version 1
// overfit the post-draft rolling test). pool = 0 switches off the position deviations (one slope per input for everyone; used for single-position fits
// and the "complete pooling" comparison). Rows must be sorted by position; start/len give each position's block.
data {
  int<lower=1> N; int<lower=1> K; int<lower=1> P;
  matrix[N, K] X;
  array[N] int<lower=1, upper=4> y;
  array[P] int<lower=1> start; array[P] int<lower=1> len;
  matrix<lower=0, upper=1>[P, K] has;        // 1 if the position uses input k
  vector<lower=0, upper=1>[K] free;          // 1 = weakly informative wide prior (log_pick, like "unpenalized" in the live enet)
  int<lower=0, upper=1> pool;
  int<lower=0, upper=1> one_tau;            // 1 = a single spread shared by every input (one credibility number)
}
parameters {
  real<lower=0> sigma_mu;                    // global size of shared effects (learned shrinkage, like a Bayesian ridge)
  vector[K] mu_raw;
  vector<lower=0>[K] tau;                   // per-input spread (one_tau = 0)
  real<lower=0> tau0;                        // shared spread (one_tau = 1)
  matrix[P, K] z;
  array[P] ordered[3] cut;                   // each position keeps its own base rates (cutpoints)
}
transformed parameters {
  vector[K] mu = mu_raw .* (free * 3 + (1 - free) * sigma_mu);
  vector[K] tau_eff = one_tau ? rep_vector(tau0, K) : tau;
  matrix[P, K] beta;
  for (p in 1:P) beta[p] = has[p] .* (mu' + pool * (tau_eff' .* z[p]));
}
model {
  sigma_mu ~ normal(0, 1);
  mu_raw ~ std_normal();
  tau ~ normal(0, 0.5);
  tau0 ~ normal(0, 0.5);
  to_vector(z) ~ std_normal();
  for (p in 1:P) {
    cut[p] ~ normal(0, 5);
    y[start[p]:(start[p] + len[p] - 1)] ~ ordered_logistic(X[start[p]:(start[p] + len[p] - 1)] * beta[p]', cut[p]);
  }
}
