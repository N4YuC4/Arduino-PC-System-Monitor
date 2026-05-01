#pragma once
#include <stdarg.h>
#include <stdint.h>
namespace Eloquent {
    namespace ML {
        namespace Port {
            class SVM {
                public:
                    /**
                    * Predict class for features vector
                    */
                    int predict(const float *x) {
                        float kernels[27] = { 0 };
                        float decisions[3] = { 0 };
                        int votes[3] = { 0 };
                        kernels[0] = compute_kernel(x,   0.4  , 20.7  , 0.0  , 4.7 );
                        kernels[1] = compute_kernel(x,   0.4  , 20.3  , 0.0  , 4.7 );
                        kernels[2] = compute_kernel(x,   0.4  , 21.4  , 0.0  , 4.7 );
                        kernels[3] = compute_kernel(x,   1.1  , 21.9  , 0.0  , 4.7 );
                        kernels[4] = compute_kernel(x,   23.3  , 24.4  , 0.0  , 4.7 );
                        kernels[5] = compute_kernel(x,   17.2  , 46.3  , 0.0  , 4.7 );
                        kernels[6] = compute_kernel(x,   22.8  , 28.6  , 0.0  , 4.7 );
                        kernels[7] = compute_kernel(x,   1.1  , 45.9  , 0.0  , 4.7 );
                        kernels[8] = compute_kernel(x,   18.2  , 47.3  , 0.0  , 4.7 );
                        kernels[9] = compute_kernel(x,   1.5  , 44.9  , 0.0  , 4.7 );
                        kernels[10] = compute_kernel(x,   0.4  , 19.4  , 0.0  , 4.7 );
                        kernels[11] = compute_kernel(x,   2.3  , 46.9  , 0.0  , 4.7 );
                        kernels[12] = compute_kernel(x,   0.2  , 31.9  , 0.0  , 4.7 );
                        kernels[13] = compute_kernel(x,   4.2  , 22.5  , 0.0  , 4.7 );
                        kernels[14] = compute_kernel(x,   1.5  , 46.0  , 0.0  , 4.7 );
                        kernels[15] = compute_kernel(x,   8.9  , 48.0  , 0.0  , 4.7 );
                        kernels[16] = compute_kernel(x,   1.1  , 44.9  , 0.0  , 4.7 );
                        kernels[17] = compute_kernel(x,   3.1  , 41.9  , 0.0  , 4.7 );
                        kernels[18] = compute_kernel(x,   1.3  , 46.5  , 0.0  , 4.7 );
                        kernels[19] = compute_kernel(x,   0.6  , 22.2  , 0.0  , 4.7 );
                        kernels[20] = compute_kernel(x,   6.5  , 23.3  , 0.0  , 4.7 );
                        kernels[21] = compute_kernel(x,   2.5  , 32.9  , 0.0  , 4.7 );
                        kernels[22] = compute_kernel(x,   15.9  , 38.1  , 0.0  , 5.0 );
                        kernels[23] = compute_kernel(x,   13.8  , 63.0  , 0.0  , 4.7 );
                        kernels[24] = compute_kernel(x,   3.2  , 50.7  , 0.0  , 4.7 );
                        kernels[25] = compute_kernel(x,   13.5  , 48.6  , 0.0  , 4.7 );
                        kernels[26] = compute_kernel(x,   4.9  , 23.2  , 0.0  , 5.9 );
                        decisions[0] = 22.197614718039
                        + kernels[0]
                        + kernels[1] * 0.452321468759
                        + kernels[2]
                        + kernels[3]
                        + kernels[4] * 0.371834835652
                        - kernels[10]
                        - kernels[13]
                        - kernels[19]
                        + kernels[20] * -0.82415630441
                        ;
                        decisions[1] = 23.2574832767
                        + kernels[3] * 0.752318976778
                        + kernels[4] * 0.160181596215
                        + kernels[26] * -0.912500572992
                        ;
                        decisions[2] = 8.050520875127
                        + kernels[5] * 0.83894283264
                        + kernels[6] * 0.436089583218
                        + kernels[7] * 0.658926638536
                        + kernels[8] * 0.999985380754
                        + kernels[9] * 0.00417719135
                        + kernels[10] * 0.065037482081
                        + kernels[11] * 0.279542616747
                        + kernels[12] * 0.002141219172
                        + kernels[14] * 0.005238237674
                        + kernels[15] * 0.663208013827
                        + kernels[16] * 4.8761687e-05
                        + kernels[17] * 3.1168486e-05
                        + kernels[18]
                        + kernels[21] * 0.046630873828
                        - kernels[22]
                        - kernels[23]
                        - kernels[24]
                        - kernels[25]
                        - kernels[26]
                        ;
                        votes[decisions[0] > 0 ? 0 : 1] += 1;
                        votes[decisions[1] > 0 ? 0 : 2] += 1;
                        votes[decisions[2] > 0 ? 1 : 2] += 1;
                        int val = votes[0];
                        int idx = 0;

                        for (int i = 1; i < 3; i++) {
                            if (votes[i] > val) {
                                val = votes[i];
                                idx = i;
                            }
                        }

                        return idx;
                    }

                protected:
                    /**
                    * Compute kernel between feature vector and support vector.
                    * Kernel type: linear
                    */
                    float compute_kernel(const float *x, ...) {
                        va_list w;
                        va_start(w, 4);
                        float kernel = 0.0;

                        for (uint16_t i = 0; i < 4; i++) {
                            kernel += x[i] * va_arg(w, double);
                        }

                        return kernel;
                    }
                };
            }
        }
    }