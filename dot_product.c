/* Bai 1: Tinh tich vo huong cua hai vector bang OpenMP (ngon ngu C, ban console)
 *
 * Bien dich:  gcc -O2 -fopenmp dot_product.c -o dot_product_c.exe -lm
 * Chay:       dot_product_c.exe [N] [p1 p2 ...]
 *   vi du:    dot_product_c.exe                       (N = 100,000,000; p = 2 4 6)
 *             dot_product_c.exe 1000000               (Kich ban 2: N = 1,000,000)
 *             dot_product_c.exe 100000000 2 4 8 16    (tu chon so luong)
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>

#define NUM_RUNS 3
#define MAX_TESTS 64

typedef struct
{
    long long N;
    int threads;
    double t_seq;
    double t_par;
    double speedup;
    double efficiency;
} ResultRow;

/* Vong lap tuan tu: moc doi chung de do Speedup */
double run_sequential_dot_product(long long N, const double *A, const double *B, double *result)
{
    double total_time = 0.0;

    for (int run = 0; run < NUM_RUNS; ++run)
    {
        double sum = 0.0;
        double start_time = omp_get_wtime();

        for (long long i = 0; i < N; ++i)
        {
            sum += A[i] * B[i];
        }

        total_time += (omp_get_wtime() - start_time);
        *result = sum;
    }
    return total_time / NUM_RUNS;
}

/* Vong lap song song voi reduction */
double execute_parallel_dot_product(long long N, const double *A, const double *B,
                                    int num_threads, double *final_result)
{
    double total_time = 0.0;

    for (int run = 0; run < NUM_RUNS; ++run)
    {
        double local_sum = 0.0;
        omp_set_num_threads(num_threads);

        double start_time = omp_get_wtime();

#pragma omp parallel for reduction(+ : local_sum)
        for (long long i = 0; i < N; ++i)
        {
            local_sum += A[i] * B[i];
        }

        total_time += (omp_get_wtime() - start_time);
        *final_result = local_sum;
    }
    return total_time / NUM_RUNS;
}

void print_table(const ResultRow *rows, int count)
{
    printf("\n%-16s%-8s%-14s%-14s%-12s%-12s\n", "N", "p", "T_seq (s)", "T_par (s)", "Speedup", "Efficiency");
    printf("----------------------------------------------------------------------------\n");
    for (int i = 0; i < count; ++i)
    {
        printf("%-16lld%-8d%-14.6f%-14.6f%-12.2f%-12.2f\n",
               rows[i].N, rows[i].threads, rows[i].t_seq, rows[i].t_par,
               rows[i].speedup, rows[i].efficiency);
    }
}

void export_csv(const ResultRow *rows, int count, const char *filename)
{
    FILE *f = fopen(filename, "w");
    if (!f)
    {
        fprintf(stderr, "Khong the ghi file %s\n", filename);
        return;
    }
    fprintf(f, "N,p,T_seq(s),T_par(s),Speedup,Efficiency\n");
    for (int i = 0; i < count; ++i)
    {
        fprintf(f, "%lld,%d,%.6f,%.6f,%.4f,%.4f\n",
                rows[i].N, rows[i].threads, rows[i].t_seq, rows[i].t_par,
                rows[i].speedup, rows[i].efficiency);
    }
    fclose(f);
    printf("\nDa luu: %s\n", filename);
}

int main(int argc, char *argv[])
{
    long long N = 100000000LL;
    int thread_tests[MAX_TESTS] = {2, 4, 6};
    int num_tests = 3;

    if (argc >= 2)
    {
        N = atoll(argv[1]);
        if (N < 1000)
            N = 1000;
    }
    if (argc >= 3)
    {
        num_tests = 0;
        for (int k = 2; k < argc && num_tests < MAX_TESTS; ++k)
        {
            int p = atoi(argv[k]);
            if (p >= 1)
                thread_tests[num_tests++] = p;
        }
    }

    printf("=== BAI 1: TICH VO HUONG (OpenMP, C) ===\n");
    printf("Kich thuoc vector N = %lld\n", N);
    printf("So luong luong toi da cua may: %d\n", omp_get_max_threads());
    printf("Bo nho can cap phat: %.2f GB\n",
           (2.0 * (double)N * sizeof(double)) / (1024.0 * 1024.0 * 1024.0));

    printf("\nDang cap phat va khoi tao vector...\n");
    double *A = (double *)malloc((size_t)N * sizeof(double));
    double *B = (double *)malloc((size_t)N * sizeof(double));
    if (!A || !B)
    {
        fprintf(stderr, "Khong du RAM de cap phat N = %lld. Hay giam N.\n", N);
        free(A);
        free(B);
        return 1;
    }
    for (long long i = 0; i < N; ++i)
    {
        A[i] = 1.0;
        B[i] = 2.0;
    }

    printf("Dang chay tuan tu...\n");
    double result_seq = 0.0;
    double time_seq = run_sequential_dot_product(N, A, B, &result_seq);

    ResultRow rows[MAX_TESTS + 1];
    int count = 0;
    rows[count++] = (ResultRow){N, 1, time_seq, time_seq, 1.0, 1.0};

    for (int k = 0; k < num_tests; ++k)
    {
        int p = thread_tests[k];
        if (p == 1)
            continue;
        printf("Dang chay song song voi %d luong...\n", p);

        double result_par = 0.0;
        double time_par = execute_parallel_dot_product(N, A, B, p, &result_par);

        /* Kiem tra tinh dung dan so voi ban tuan tu */
        double rel_err = fabs(result_par - result_seq) / fabs(result_seq);
        if (rel_err > 1e-9)
        {
            fprintf(stderr, "CANH BAO: ket qua song song khac tuan tu (sai so tuong doi = %g)\n", rel_err);
        }

        double speedup = (time_par > 0) ? (time_seq / time_par) : 0.0;
        double efficiency = speedup / p;
        rows[count++] = (ResultRow){N, p, time_seq, time_par, speedup, efficiency};
    }

    printf("\nKet qua phep nhan (tuan tu): %.2f\n", result_seq);
    print_table(rows, count);
    export_csv(rows, count, "vector_benchmark_results_c.csv");

    free(A);
    free(B);
    return 0;
}
