// Independently integrate the four real-mode state equations for the odd law.
// c++ -O3 -std=c++17 scripts/bow_saturation_time.cpp -o /tmp/bow-time && /tmp/bow-time
#include <array>
#include <cmath>
#include <iostream>
#include <iomanip>
using X=std::array<double,4>;
constexpr double p1=0.790569415042094833,p2=0.968245836551854221;
X velocity(const X &x){
    double v=p1*x[2]+p2*x[3],f=(.032+.0015-v*v)*v;
    return {x[2],x[3],-x[0]-.02*x[2]+p1*f,-4.41*x[1]-.03*x[3]+p2*f};
}
X step(X x,double t){
    X a=velocity(x),w=x;
    for(int i=0;i<4;i++)w[i]=x[i]+.5*t*a[i];
    X b=velocity(w);
    for(int i=0;i<4;i++)w[i]=x[i]+.5*t*b[i];
    X c=velocity(w);
    for(int i=0;i<4;i++)w[i]=x[i]+t*c[i];
    X d=velocity(w);
    for(int i=0;i<4;i++)x[i]+=t*(a[i]+2*b[i]+2*c[i]+d[i])/6;
    return x;
}
int main(){
    std::cout <<std::setprecision(12);
    for(double h:{.07,.035,.0175}) for(int j:{0,1}){
        X x=j==0? X{.02,.002,0,0}:X{.002,.02,0,0};
        double E1=0,E2=0;
        for(int k=0;k<std::lround(28000/h);k++){
            x=step(x,h);
            if(k+1>std::lround(26600/h)){
                E1+=x[2]*x[2]+x[0]*x[0]; E2+=x[3]*x[3]+4.41*x[1]*x[1];
            }
        }
        std::cout<< h<<" "<<j<<" "<<E2/(E1+E2)<<"\n";
    }
}
