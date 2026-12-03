# Journal re-analysis (post hoc): mixed-effects logistic regression of repair direction on divergence kind.
# Run on any machine with R: install.packages(c("lme4", "performance")); Rscript glmm.R  (from this folder)
# Input: items.csv (build_dataset.py). Primary: GPT final kinds; check: Claude final kinds. UNCLEAR and BOTH excluded.
suppressMessages(library(lme4))
d <- read.csv("items.csv", stringsAsFactors = FALSE)
d <- subset(d, direction %in% c("SPEC", "IMPL"))
d$spec <- as.integer(d$direction == "SPEC")
for (k in c("gpt_kind", "claude_kind")) {
  x <- subset(d, d[[k]] %in% c("DELIBERATE", "ACCIDENTAL"))
  x$deliberate <- as.integer(x[[k]] == "DELIBERATE")
  cat("\n==", k, ": n =", nrow(x), "items,", length(unique(x$repo)), "repos,", length(unique(x$cluster)), "fixes\n")
  # random intercepts for repository and fix cluster; sample as fixed effect (5 levels)
  m <- glmer(spec ~ deliberate + sample + (1 | repo) + (1 | cluster), data = x, family = binomial,
             control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
  print(summary(m)$coefficients["deliberate", ])
  ci <- confint(m, parm = "deliberate", method = "Wald")
  cat("OR(deliberate) =", round(exp(fixef(m)["deliberate"]), 1), " 95% Wald CI [", round(exp(ci[1]), 1), ",", round(exp(ci[2]), 1), "]\n")
  print(VarCorr(m))
  # Firth-type check for quasi-separation (accidental arm has very few SPEC): report also a model without the fix random effect
  m2 <- glmer(spec ~ deliberate + sample + (1 | repo), data = x, family = binomial, control = glmerControl(optimizer = "bobyqa"))
  cat("repo-only RE: OR(deliberate) =", round(exp(fixef(m2)["deliberate"]), 1), "\n")
}
