#!/bin/bash
# Build zstd, googletest and benchmark into a local prefix, then the Longfellow mdoc benchmark (HEAD and the issuer-hiding branch).
set -e
P=/home/claude/tools/deps
B=/home/claude/tools/deps_build
S=/home/claude/tools/deps_src
mkdir -p $P/include $P/lib $B
echo "== zstd =="; make -C $S/zstd/lib -j2 libzstd.a > $B/zstd.log 2>&1
cp $S/zstd/lib/libzstd.a $P/lib/ && cp $S/zstd/lib/zstd.h $S/zstd/lib/zstd_errors.h $S/zstd/lib/zdict.h $P/include/
echo "== googletest =="
cmake -S $S/googletest -B $B/gtest -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_CXX_COMPILER=clang++ > $B/gtest.log 2>&1
cmake --build $B/gtest -j2 >> $B/gtest.log 2>&1 && cmake --install $B/gtest >> $B/gtest.log 2>&1
echo "== benchmark =="
cmake -S $S/benchmark -B $B/benchmark -DCMAKE_BUILD_TYPE=Release -DBENCHMARK_ENABLE_TESTING=OFF -DBENCHMARK_ENABLE_GTEST_TESTS=OFF -DBENCHMARK_ENABLE_WERROR=OFF -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_CXX_COMPILER=clang++ > $B/benchmark.log 2>&1
cmake --build $B/benchmark -j2 >> $B/benchmark.log 2>&1 && cmake --install $B/benchmark >> $B/benchmark.log 2>&1
echo "== longfellow HEAD: configure =="
cd /home/claude/longfellow-zk/longfellow-zk
CXX=clang++ cmake -D CMAKE_BUILD_TYPE=Release -S lib -B build -DCMAKE_PREFIX_PATH=$P -DCMAKE_CXX_FLAGS="-I$P/include" -DCMAKE_EXE_LINKER_FLAGS="-L$P/lib" -DCMAKE_SHARED_LINKER_FLAGS="-L$P/lib" > build_configure.log 2>&1
echo "== longfellow HEAD: mdoc_zk_test =="
(cd build && make mdoc_zk_test -j2 > ../build_make.log 2>&1)
echo "== poc: configure =="
cd /home/claude/longfellow-zk/poc
CXX=clang++ cmake -D CMAKE_BUILD_TYPE=Release -S lib -B build -DCMAKE_PREFIX_PATH=$P -DCMAKE_CXX_FLAGS="-I$P/include" -DCMAKE_EXE_LINKER_FLAGS="-L$P/lib" -DCMAKE_SHARED_LINKER_FLAGS="-L$P/lib" > build_configure.log 2>&1
echo "== poc: issuer_hiding_eval_test, merged_credential_test =="
(cd build && make issuer_hiding_eval_test merged_credential_test -j2 > ../build_make.log 2>&1)
echo ALL_BUILDS_OK
