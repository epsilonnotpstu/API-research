# Journal re-analysis (POST HOC, written 2026-12-05 after glmm.R's output): penalised mixed-effects logistic regression.
# Why: glmm.R's model with a random intercept per fix cluster is degenerate (cluster SD ~49) because repair direction is a
# fix-level attribute, so items inside a fix are (quasi-)perfectly separated; the ML odds ratios are not interpretable.
# This script regularises the fixed effects with weakly informative normal priors (Gelman et al. 2008 style, sd 2.5 on the
# log-odds scale; intercept sd 10) and the variance components with blme's default Wishart prior, and also fits a
# fix-level model (one row per fix: majority kind; ties dropped) with the same prior.
# Run: install.packages("blme"); Rscript glmm_blme.R  (from this folder). Input: items.csv.
suppressMessages({library(lme4); library(blme)})
d <- read.csv("items.csv", stringsAsFactors = FALSE)
d <- subset(d, direction %in% c("SPEC", "IMPL"))
d$spec <- as.integer(d$direction == "SPEC")
pr <- "normal(sd = c(10, rep(2.5, 5)))"   # intercept + deliberate + 4 sample contrasts
for (k in c("gpt_kind", "claude_kind")) {
  x <- subset(d, d[[k]] %in% c("DELIBERATE", "ACCIDENTAL"))
  x$deliberate <- as.integer(x[[k]] == "DELIBERATE")
  cat("\n==", k, ": n =", nrow(x), "items,", length(unique(x$repo)), "repos,", length(unique(x$cluster)), "fixes\n")
  for (f in c("spec ~ deliberate + sample + (1 | repo) + (1 | cluster)", "spec ~ deliberate + sample + (1 | repo)")) {
    m <- bglmer(as.formula(f), data = x, family = binomial, fixef.prior = pr,
                control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
    b <- fixef(m)["deliberate"]; se <- sqrt(vcov(m)["deliberate", "deliberate"])
    cat(f, "\n  OR(deliberate) =", round(exp(b), 1), " 95% Wald CI [", round(exp(b - 1.96 * se), 1), ",",
        round(exp(b + 1.96 * se), 1), "]  z =", round(b / se, 2), "\n")
    print(VarCorr(m))
  }
  # fix-level: one row per fix cluster (direction is constant within a fix in this corpus; check printed)
  g <- aggregate(cbind(spec, deliberate) ~ cluster + repo + sample, data = x, FUN = mean)
  cat("  fixes with mixed direction:", sum(g$spec > 0 & g$spec < 1), " ties in kind:", sum(g$deliberate == 0.5), "\n")
  g <- subset(g, deliberate != 0.5 & (spec == 0 | spec == 1)); g$deliberate <- as.integer(g$deliberate > 0.5)
  mf <- bglmer(spec ~ deliberate + sample + (1 | repo), data = g, family = binomial, fixef.prior = pr,
               control = glmerControl(optimizer = "bobyqa"))
  b <- fixef(mf)["deliberate"]; se <- sqrt(vcov(mf)["deliberate", "deliberate"])
  cat("  fix-level (n =", nrow(g), "fixes): OR(deliberate) =", round(exp(b), 1), " 95% Wald CI [",
      round(exp(b - 1.96 * se), 1), ",", round(exp(b + 1.96 * se), 1), "]\n")
  print(table(kind = g$deliberate, spec = g$spec))
}
