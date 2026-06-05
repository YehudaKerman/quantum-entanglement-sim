//************************************************************
//entanglement.cpp
//Numerical simulation of quantum entanglement dynamics
//in a two-qubit system using the Liouville-von Neumann equation.
//
//Hamiltonian:
//  H = 0.5*omegaA*(sz x I) + 0.5*omegaB*(I x sz) + J*(sx x sx)
//
//Method: 4th-order Runge-Kutta (RK4)
//
//Output: results.dat
//  Columns: Time  Entropy  Prob_A_0  Prob_B_0  rx  ry  rz
//
//Usage:
//  ./entanglement              -- interactive input
//  ./entanglement input.dat    -- read parameters from file
//
//Input file format:
//  omegaA omegaB J dt Tmax Tmeasure stateChoice [pA pB]
//************************************************************

#include <iostream>
#include <complex>
#include <iomanip>
#include <fstream>
#include <cmath>
#include <utility>
using namespace std;

typedef complex<double> cdouble;

//************************************************************
//class Matrix<N> : N x N matrix over C
//Used as Matrix<2> for single-qubit operators (2x2)
//and Matrix<4> for two-qubit operators (4x4)
//************************************************************
template<int N>
class Matrix {
public:
    cdouble data[N][N];

    //Constructor: zero-initialise all elements
    Matrix(){
        for(int i=0;i<N;i++)
            for(int j=0;j<N;j++)
                data[i][j] = cdouble(0,0);
    }//Matrix()

    cdouble&       operator()(int i,int j)       { return data[i][j]; }
    const cdouble& operator()(int i,int j) const { return data[i][j]; }

    //Static factory: returns N x N identity matrix
    static Matrix identity(){
        Matrix I;
        for(int i=0;i<N;i++)
            I(i,i) = cdouble(1,0);
        return I;
    }//identity()

    //Element-wise addition: C(i,j) = A(i,j) + B(i,j)
    Matrix operator+(const Matrix& B) const {
        Matrix C;
        for(int i=0;i<N;i++) for(int j=0;j<N;j++) C(i,j)=data[i][j]+B(i,j);
        return C;
    }//operator+

    //Element-wise subtraction: C(i,j) = A(i,j) - B(i,j)
    Matrix operator-(const Matrix& B) const {
        Matrix C;
        for(int i=0;i<N;i++) for(int j=0;j<N;j++) C(i,j)=data[i][j]-B(i,j);
        return C;
    }//operator-

    //Scalar multiplication: C(i,j) = c * A(i,j)
    Matrix operator*(const cdouble& c) const {
        Matrix C;
        for(int i=0;i<N;i++) for(int j=0;j<N;j++) C(i,j)=c*data[i][j];
        return C;
    }//operator*(cdouble)

    //Matrix product: C(i,k) = sum_j A(i,j)*B(j,k)
    Matrix operator*(const Matrix& B) const {
        Matrix C;
        for(int i=0;i<N;i++)
            for(int k=0;k<N;k++){
                cdouble s(0,0);
                for(int j=0;j<N;j++) s += data[i][j]*B(j,k);
                C(i,k)=s;
            }
        return C;
    }//operator*(Matrix)

    //Determinant (valid for 2x2 only): det = a00*a11 - a01*a10
    cdouble det() const {
        return data[0][0]*data[1][1] - data[0][1]*data[1][0];
    }//det()

    //Eigenvalues of a 2x2 Hermitian matrix with Tr=1
    //Uses analytic formula: lambda_pm = (1 +/- sqrt(1 - 4*det)) / 2
    //Clamps to [0,1] to suppress numerical noise
    pair<double,double> eigenvalues() const {
        double disc = sqrt(max(0.0, 1.0 - 4.0*det().real()));
        double lp = max(0.0, (1.0 + disc) / 2.0);
        double lm = max(0.0, (1.0 - disc) / 2.0);
        return {lp, lm};
    }//eigenvalues()

    //Commutator: [A,B] = A*B - B*A
    Matrix commutator(const Matrix& B) const {
        return (*this)*B - B*(*this);
    }//commutator()

    //Normalize: returns A / Tr(A)  (keeps Tr(rho)=1 after RK4 step)
    Matrix normalize() const {
        return (*this) * (cdouble(1,0) / trace());
    }//normalize()

    //Hermitian conjugate: C(i,j) = conj(A(j,i))
    Matrix dagger() const {
        Matrix C;
        for(int i=0;i<N;i++) for(int j=0;j<N;j++) C(j,i)=conj(data[i][j]);
        return C;
    }//dagger()

    //Trace: Tr(A) = sum_i A(i,i)
    cdouble trace() const {
        cdouble tr(0,0);
        for(int i=0;i<N;i++) tr+=data[i][i];
        return tr;
    }//trace()

    //Formatted print to output stream (default: cout)
    void print(ostream& out=cout) const {
        out << fixed << setprecision(6);
        for(int i=0;i<N;i++){
            for(int j=0;j<N;j++)
                out << setw(22) << "(" << data[i][j].real() << "," << data[i][j].imag() << ")";
            out << endl;
        }
    }//print()

};//class Matrix<N>

//Convenience typedefs
typedef Matrix<2> Matrix2;
typedef Matrix<4> Matrix4;

//Non-member scalar multiplication: c*A, r*A, A*r
template<int N> Matrix<N> operator*(const cdouble& c, const Matrix<N>& A){ return A*c; }
template<int N> Matrix<N> operator*(double r,         const Matrix<N>& A){ return A*cdouble(r,0); }
template<int N> Matrix<N> operator*(const Matrix<N>& A, double r)        { return A*cdouble(r,0); }

//************************************************************
//tensor
//Kronecker product of two 2x2 matrices: C = A (x) B  (4x4)
//C(2i+r, 2j+s) = A(i,j) * B(r,s)
//
//INPUT:
//  Matrix2 A : operator acting on qubit A (first qubit)
//  Matrix2 B : operator acting on qubit B (second qubit)
//OUTPUT:
//  Matrix4 C : 4x4 Kronecker product A (x) B
//************************************************************
inline Matrix4 tensor(const Matrix2& A, const Matrix2& B){
    Matrix4 C;
    for(int i=0;i<2;i++)
        for(int j=0;j<2;j++)
            for(int r=0;r<2;r++)
                for(int s=0;s<2;s++)
                    C(2*i+r, 2*j+s) = A(i,j)*B(r,s);
    return C;
}//tensor

//************************************************************
//partialTraceA
//Partial trace over qubit A: rhoB = Tr_A(rho)
//rhoB(r,s) = sum_i rho(2i+r, 2i+s)  for i=0,1
//
//INPUT:
//  Matrix4 rho : two-qubit density matrix (4x4)
//OUTPUT:
//  Matrix2 rhoB : reduced density matrix of qubit B (2x2)
//************************************************************
inline Matrix2 partialTraceA(const Matrix4& rho){
    Matrix2 rhoB;
    for(int r=0;r<2;r++)
        for(int s=0;s<2;s++)
            rhoB(r,s) = rho(r,s) + rho(2+r, 2+s);
    return rhoB;
}//partialTraceA

//************************************************************
//partialTraceB
//Partial trace over qubit B: rhoA = Tr_B(rho)
//rhoA(i,j) = sum_r rho(2i+r, 2j+r)  for r=0,1
//
//INPUT:
//  Matrix4 rho : two-qubit density matrix (4x4)
//OUTPUT:
//  Matrix2 rhoA : reduced density matrix of qubit A (2x2)
//************************************************************
inline Matrix2 partialTraceB(const Matrix4& rho){
    Matrix2 rhoA;
    for(int i=0;i<2;i++)
        for(int j=0;j<2;j++)
            rhoA(i,j) = rho(2*i, 2*j) + rho(2*i+1, 2*j+1);
    return rhoA;
}//partialTraceB

//************************************************************
//xlogx
//Helper: x*ln(x) with correct limit at x=0  (0*ln0 = 0)
//
//INPUT:  double x >= 0
//OUTPUT: x*log(x), or 0 if x==0
//************************************************************
inline double xlogx(double x){
    return (x > 0) ? x*log(x) : 0.0;
}//xlogx

//************************************************************
//vonNeumannEntropy
//Von Neumann entropy of a 2x2 density matrix:
//  S = -Tr(rhoB * ln(rhoB)) = -lambda+ * ln(lambda+) - lambda- * ln(lambda-)
//S=0 : pure state (no entanglement)
//S=ln(2) : maximally entangled state
//
//INPUT:
//  Matrix2 rhoB : reduced density matrix of qubit B
//OUTPUT:
//  double S : von Neumann entropy (>= 0)
//************************************************************
inline double vonNeumannEntropy(const Matrix2& rhoB){
    auto [lp, lm] = rhoB.eigenvalues();
    return -xlogx(lp) - xlogx(lm);
}//vonNeumannEntropy

//************************************************************
//measure
//Projective measurement of qubit A in the |0> state.
//Applies the operator P_A x I_B and renormalizes:
//  rho_new = (P_A x I) * rho * (P_A x I) / Tr(numerator)
//where P_A = |0><0|
//
//INPUT:
//  Matrix4 rho : two-qubit density matrix before measurement
//  Matrix2 I2  : 2x2 identity matrix
//OUTPUT:
//  Matrix4 : post-measurement density matrix (normalized)
//************************************************************
inline Matrix4 measure(const Matrix4& rho, const Matrix2& I2){
    Matrix2 P;
    P(0,0) = cdouble(1,0);        // P_A = |0><0|
    Matrix4 M   = tensor(P, I2);  // P_A x I_B
    Matrix4 num = M * rho * M;
    return num.normalize();
}//measure

//************************************************************
//drhodt
//Right-hand side of the Liouville-von Neumann equation:
//  d(rho)/dt = -i * [H, rho]
//
//INPUT:
//  Matrix4 rho : current density matrix
//  Matrix4 H   : system Hamiltonian
//OUTPUT:
//  Matrix4 : time derivative of rho
//************************************************************
inline Matrix4 drhodt(const Matrix4& rho, const Matrix4& H){
    return cdouble(0,-1) * H.commutator(rho);
}//drhodt

//************************************************************
//main
//************************************************************
int main(int argc, char* argv[]){

    //----------------------------------------------------------
    // Parameters
    //----------------------------------------------------------
    double omegaA, omegaB, J, dt, Tmax, Tmeasure;
    int    stateChoice;
    double pA=0.5, pB=0.5;   // used only for stateChoice==4

    ofstream fout("results.dat");
    fout << "Time Entropy Prob_A_0 Prob_B_0 rx_A ry_A rz_A rx_B ry_B rz_B" << endl;

    if(argc > 1){
        //-- Read parameters from file --
        ifstream fin(argv[1]);
        if(!fin){ cerr << "Cannot open file: " << argv[1] << endl; return 1; }
        fin >> omegaA >> omegaB >> J >> dt >> Tmax >> Tmeasure >> stateChoice;
        if(stateChoice == 4) fin >> pA >> pB;
        fin.close();
    } else {
        //-- Interactive terminal input --
        cout << "=== Two-Qubit Entanglement Simulation ===" << endl;
        cout << "omegaA (qubit A frequency): ";  cin >> omegaA;
        cout << "omegaB (qubit B frequency): ";  cin >> omegaB;
        cout << "J (coupling strength):      ";  cin >> J;
        double Emax = sqrt(pow((omegaA+omegaB)/2.0, 2) + J*J);
        cout << "dt     (recommended < " << 0.1/Emax << "): "; cin >> dt;
        cout << "Tmax   (total time):        ";  cin >> Tmax;
        cout << "Tmeasure (measurement time, 0 to skip): "; cin >> Tmeasure;
        cout << endl;
        cout << "Initial state:" << endl;
        cout << "  1 = |00>        (product state, no entanglement)" << endl;
        cout << "  2 = |11>        (product state, no entanglement)" << endl;
        cout << "  3 = |++>        (|+>|+>, superposition product state)" << endl;
        cout << "  4 = custom      (product state with given probabilities)" << endl;
        cout << "  5 = Bell state  (|00>+|11>)/sqrt(2), maximally entangled" << endl;
        cout << "  6 = |01>        (A=|0>, B=|1>, opposite poles on Bloch sphere)" << endl;
        cout << "Choice: ";
        cin >> stateChoice;
        if(stateChoice == 4){
            cout << "pA (probability of |1>_A, e.g. 0.8): "; cin >> pA;
            cout << "pB (probability of |1>_B, e.g. 0.2): "; cin >> pB;
        }
    }

    //-- Validate dt against stability criterion --
    double Emax = sqrt(pow((omegaA+omegaB)/2.0, 2) + J*J);
    if(dt > 0.1/Emax){
        cerr << "Error: dt=" << dt << " is too large. Please use dt < "
             << 0.1/Emax << endl;
        return 1;
    }

    //----------------------------------------------------------
    // Pauli matrices and identity
    //----------------------------------------------------------
    Matrix2 sx, sy, sz, I2;
    I2 = Matrix2::identity();
    sz(0,0) = cdouble( 1,0);  sz(1,1) = cdouble(-1,0);
    sx(0,1) = cdouble( 1,0);  sx(1,0) = cdouble( 1,0);
    sy(0,1) = cdouble( 0,-1); sy(1,0) = cdouble( 0, 1);

    //----------------------------------------------------------
    // Initial density matrix rho(t=0)
    //----------------------------------------------------------
    Matrix4 rho;
    switch(stateChoice){
        case 1:{  // |00><00|
            rho(0,0) = cdouble(1,0);
            break;
        }
        case 2:{  // |11><11|
            rho(3,3) = cdouble(1,0);
            break;
        }
        case 3:{  // |++> x |++> : rho(i,j) = 0.25 for all i,j
            for(int i=0;i<4;i++) for(int j=0;j<4;j++) rho(i,j) = cdouble(0.25,0);
            break;
        }
        case 4:{  // custom product state: pA=P(|1>_A), pB=P(|1>_B)
            // amplitudes: c[k] for basis |00>,|01>,|10>,|11>
            double c[4] = { sqrt((1-pA)*(1-pB)), sqrt((1-pA)*pB),
                            sqrt(pA*(1-pB)),      sqrt(pA*pB) };
            for(int i=0;i<4;i++) for(int j=0;j<4;j++) rho(i,j) = cdouble(c[i]*c[j],0);
            break;
        }
        case 5:{  // Bell state (|00>+|11>)/sqrt(2)
            rho(0,0)=cdouble(0.5,0); rho(0,3)=cdouble(0.5,0);
            rho(3,0)=cdouble(0.5,0); rho(3,3)=cdouble(0.5,0);
            break;
        }
        case 6:{  // |01><01| : A=|0> (north pole), B=|1> (south pole)
            rho(1,1) = cdouble(1,0);
            break;
        }
        default:
            cerr << "Invalid state choice." << endl; return 1;
    }

    //----------------------------------------------------------
    // Hamiltonian: H = 0.5*omegaA*(sz x I) + 0.5*omegaB*(I x sz) + J*(sx x sx)
    //----------------------------------------------------------
    Matrix4 H = tensor(sz,I2)*0.5*omegaA + tensor(I2,sz)*0.5*omegaB + J*tensor(sx,sx);

    //----------------------------------------------------------
    // RK4 time evolution loop
    //----------------------------------------------------------
    for(double t=0; t<=Tmax; t+=dt){

        // Compute observables from current rho
        Matrix2 rhoB  = partialTraceA(rho);
        Matrix2 rhoA  = partialTraceB(rho);
        double  S     = vonNeumannEntropy(rhoB);
        double  probA = rho(0,0).real() + rho(1,1).real(); // P(qubit A = |0>)
        double  probB = rho(0,0).real() + rho(2,2).real(); // P(qubit B = |0>)
        double  rxA   = (rhoA * sx).trace().real();         // Bloch vector qubit A
        double  ryA   = (rhoA * sy).trace().real();
        double  rzA   = (rhoA * sz).trace().real();
        double  rxB   = (rhoB * sx).trace().real();         // Bloch vector qubit B
        double  ryB   = (rhoB * sy).trace().real();
        double  rzB   = (rhoB * sz).trace().real();

        // Write observables to file
        fout << t << " " << S << " " << probA << " " << probB
             << " " << rxA << " " << ryA << " " << rzA
             << " " << rxB << " " << ryB << " " << rzB << "\n";

        // Projective measurement at t ~ Tmeasure
        if(Tmeasure > 0 && abs(t - Tmeasure) < dt/2)
            rho = measure(rho, I2);

        // RK4 step: rho(t+dt) = rho(t) + dt/6*(k1 + 2k2 + 2k3 + k4)
        Matrix4 k1 = drhodt(rho, H);
        Matrix4 k2 = drhodt(rho + k1*(dt/2), H);
        Matrix4 k3 = drhodt(rho + k2*(dt/2), H);
        Matrix4 k4 = drhodt(rho + k3*dt,     H);
        rho = rho + (k1 + k2*2 + k3*2 + k4)*(dt/6);
        rho = rho.normalize();
    }

    fout.close();
    cout << "Done. Results written to results.dat" << endl;
    return 0;
}//main()
