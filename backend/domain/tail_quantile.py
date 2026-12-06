import numpy as np
from fastapi import HTTPException
from sklearn.linear_model import QuantileRegressor
from sklearn.metrics import mean_pinball_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CHANNELS = ("stack_mm","flank_mm","overlap_mm")
TAU = .20


def feature_matrix(rows):
    return np.array([[row[key] for key in CHANNELS] for row in rows])


def fit(history,zones,minimum):
    if len(history)<20:
        raise HTTPException(409,"同一壳件规格至少需要二十张基线截面")
    x = feature_matrix(history)
    t = feature_matrix(zones)
    if np.any(t < x.min(axis=0)) or np.any(t > x.max(axis=0)):
        raise HTTPException(409,"现有焊区几何超出参考截面")
    y = np.asarray([row["diameter_mm"] for row in history])
    test = np.arange(len(y)) % 5 == 0
    model = make_pipeline(StandardScaler(),QuantileRegressor(quantile=TAU,alpha=.015,solver="highs"))
    model.fit(x[~test],y[~test])
    score = mean_pinball_loss(y[test],model.predict(x[test]),alpha=TAU)
    model.fit(x,y)
    estimates = model.predict(t)
    return {
        "algorithm":"linear quantile regression","tau":TAU,"reference_count":len(history),
        "holdout_pinball_mm":float(score),
        "quota_by_zone":[
            {"zone_code":zone["zone_code"],"estimated_p20_mm":float(value),"sample_min":2 if value<minimum else 1}
            for zone,value in zip(zones,estimates)
        ],
    }
