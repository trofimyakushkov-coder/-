#ifndef KNN_CONFIG_H
#define KNN_CONFIG_H

// Сколько соседей использует ваша лучшая модель. С этим k закрытые тесты
// считают RMSE на скрытой выборке — по нему строится рейтинг группы.
#ifndef KNN_K
#define KNN_K 5
#endif

#endif
