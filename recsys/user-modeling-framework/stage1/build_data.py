"""构造两个任务的数据。用法：python build_data.py <目录>
目录里需要有：从 Hugging Face yandex/yambda（版本 4dcfdd37）下载的 flat/50m/multi_event.parquet（存为 flat_50m_multi_event.parquet）、
artist_item_mapping.parquet，以及由 gru.c 编译的 gru2.so。"""
import os, sys, pathlib, numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import data
p=pathlib.Path(sys.argv[1]); data.load(p/'gru2.so'); d=data.read(p)
np.savez(p/'next.npz',**data.build_next(d,np.random.default_rng(20261228))); np.savez(p/'future.npz',**data.build_future(d)); print('完成')
