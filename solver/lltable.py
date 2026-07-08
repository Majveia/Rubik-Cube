import pickle, time, solver
t0=time.time(); n=solver.build_ll_table()
pickle.dump(solver._LLTAB, open('lltab.pkl','wb'))
print(f"built+saved {n} states in {time.time()-t0:.1f}s")
