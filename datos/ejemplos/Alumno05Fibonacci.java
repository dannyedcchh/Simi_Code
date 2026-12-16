import java.util.Scanner;

public class Alumno05Fibonacci {
    // Calcula el n-esimo termino de Fibonacci de forma iterativa
    static long fibonacci(int n) {
        long a = 0, b = 1;
        for (int i = 0; i < n; i++) {
            long t = a + b;
            a = b;
            b = t;
        }
        return a;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        for (int i = 0; i <= n; i++) {
            System.out.println(i + ": " + fibonacci(i));
        }
    }
}
