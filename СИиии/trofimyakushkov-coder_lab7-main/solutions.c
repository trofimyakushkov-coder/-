#include "lab7.h"
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Здесь реализуйте:
// 1) Хеш-таблицу своего варианта по ISU_ID:
//    - чётный ISU_ID:   цепочки на двусвязных списках (HashNode, HashBucket);
//    - нечётный ISU_ID: открытая (свободная) адресация (HashSlot, HashSlotState).
// 2) Часть 1 (уровень Base): labelEncode, wordCountTop, deduplicateStrings,
//    countDataLeakage, targetEncodeMean.
// 3) Часть 2 (уровень Hard): fitLinearDbscan, predictLinearDbscan, freeLinearDbscan,
//    fitHashDbscan, predictHashDbscan, freeHashDbscan,
//    computeSilhouetteScore, computeClusteringSSE, computeAdjustedRandIndex.
// main() писать не нужно: он находится в tests.c и benchmark.c.
