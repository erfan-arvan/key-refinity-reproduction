#!/bin/bash

KEY="java -jar -Xmx4G key-2.7-exe.jar --auto"

$KEY CUElimination/CUElimination.aer.zproof
$KEY LoopSplitting/LoopSplitting.aer.zproof
$KEY GeometricDecomposition/GeometricDecomposition.aer.zproof
