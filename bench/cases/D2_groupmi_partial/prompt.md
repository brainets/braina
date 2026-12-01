I have LFPs from four regions (PL, IL, NAc, BLA) in 10 rats, one file per rat (`rat-01.nc` to `rat-10.nc`), 8 trials each in two conditions, PP and UP. The condition is in the `condition` coordinate and the sampling rate is in the file attributes.

I want to know which pairs of regions change their dynamic coupling between PP and UP, and when, in a way that generalises to the population of rats and not only to these 10 animals. Use single-trial coupling estimated on 150 ms windows sliding by 1 ms. Correct for multiple comparisons.
