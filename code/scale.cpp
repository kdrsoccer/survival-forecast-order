// Original sensitive policy. One random number jointly encodes difficulty and warning.
#include <cstdio>
#include <cassert>
#include <cmath>
#include <random>
#include <vector>
#include <algorithm>
using namespace std;
const int N=100000; const double C=-log(.99), S=.48;
struct Init{
 int L[N];
 double t[N]; int supply[N];
 Init(){double b=0; for(int i=1;i<N;i++){
 t[i]=1.05*log(i); L[i]=(int)(6*log(i)); b+=1.4*log(i)+C; supply[i]=(int)(b/C);
 }}
}V;
struct Alert{
 double r,M1,Ms;
};
int main(){
 mt19937_64 eng(20261229);
 uniform_int_distribution<int> gen(0,29);
 int M=101;
 vector<Alert> w(N+100);
 vector<double> logs,log1k, clips, mean;
 for(int trial=0;trial<M;trial++){
  for(auto &j:w){int u=gen(eng);j.r=(u<10?4:.25);j.M1=(u<19?169./76:.25);j.Ms=(u<19?log((10*pow(4,S)+9*pow(4,-S))/19):-S*log(4));}
  int nspent=0,clipped=0;
  double growth=0,delta=1,logpr=0;
  for(int i=1;i<N;i++){
   double H=1,prefix=1,tail=0;
   for(int j=i+1;j<=i+V.L[i];j++){
    H+=prefix; prefix*=w[j].M1; tail+=w[j].Ms;
   }
   int request=max(1,(int)ceil(max(V.t[i]+log(H),(V.t[i]+tail)/S)/C));
   int funded=min(request,V.supply[i]-nspent);
   assert(funded>=1); nspent+=funded; clipped+=(request>funded); growth+=C*request;
   double a=exp(-C*funded),increment=w[i].r*(delta+a*(1.-delta));
   delta=increment/(1+increment); logpr-=log1p(increment);
   if(i==999)log1k.push_back(logpr/log(10));
  }
  logs.push_back(logpr/log(10));clips.push_back(double(clipped)/(N-1));mean.push_back(growth/(N-1));
 }
 const char* which[]={"log10_P100000","log10_P1000","fraction_clipped","mean_request"};
 int row=0;
 puts("statistic worlds min Q1 median Q3 max");
 for(auto data:{logs,log1k,clips,mean}){
  const char* label=which[row++];
  for(auto period:{21,101}){
  vector<double> a(data.begin(),data.begin()+period);
  sort(a.begin(),a.end());
  printf("%s %d %.8g %.8g %.8g %.8g %.8g\n",label,period,a[0],a[period/4],a[period/2],a[period*3/4],a[period-1]);
  }
 }
}
