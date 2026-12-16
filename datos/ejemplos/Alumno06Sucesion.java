import java.util.Scanner;

public class Alumno06Sucesion {
    /* termino k de la sucesion */
    static long termino(int k) {
        long x = 0, y = 1;
        for (int j = 0; j < k; j++) {
            long aux = x + y;
            x = y;
            y = aux;
        }
        return x;
    }

    public static void main(String[] args) {
        Scanner lector = new Scanner(System.in);
        int total = lector.nextInt();
        for (int j = 0; j <= total; j++) {
            System.out.println(j + " -> " + termino(j));
        }
    }
}
