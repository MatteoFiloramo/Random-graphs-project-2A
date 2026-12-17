# Project 2A: Why Do Epidemic Waves Fade?

This project investigates whether the behaviour of SIRS epidemic waves on
configuration-model networks is shaped by the topology of the underlying graph.
In particular, we ask whether power-law networks with finite limiting degree
variance tend to display clearer later epidemic waves, while networks with
infinite asymptotic degree variance tend to relax more quickly and show no clear
second peak.

We plan to study this question by simulating the continuous-time SIRS process on
power-law configuration-model graphs, comparing degree exponents on both sides
of `tau = 3`, and measuring later waves with one pre-specified numerical
criterion. The simulations will be compared with a degree-based mean-field
approximation, and our focused extension will examine how the simulated behaviour changes 
getting closer to the threshold.
