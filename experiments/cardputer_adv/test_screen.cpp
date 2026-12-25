// Exercise the actual layout against a 240 x 135 display with 6 x 8 text cells.
#include "src/screen.h"
#include <cassert>
#include <string>
#include <vector>

struct Display {
    int x,y,size;
    unsigned ink;
    FILE *svg=nullptr;
    struct Box { int l,t,r,b; };
    std::vector<Box> labels;
    void setTextSize(int n) { size=n; }
    void setTextColor(unsigned color) { ink=color; }
    void setCursor(int l,int t) { x=l;y=t; }
    unsigned rgb(unsigned c) {
        return (((c>>11)*255/31)<<16) | ((((c>>5)&63)*255/63)<<8) | ((c&31)*255/31);
    }
    void fillRoundRect(int l,int t,int w,int h,int radius,unsigned c) {
        assert(l>=0 && t>=0 && l+w<=240 && t+h<=135);
        if(svg) fprintf(svg,"<rect x='%d' y='%d' width='%d' height='%d' rx='%d' fill='#%06x'/>\n",l,t,w,h,radius,rgb(c));
    }
    void fillRect(int l,int t,int w,int h,unsigned c) { fillRoundRect(l,t,w,h,0,c); }
    void fillScreen(unsigned c) { labels.clear(); fillRect(0,0,240,135,c); }
    void print(const char *s) {
        int w=6*size*strlen(s);
        Box a{x,y,x+w,y+8*size};
        assert(x>=0 && y>=0 && a.r<=240 && a.b<=135);
        for(auto b:labels) assert(a.r<=b.l || a.l>=b.r || a.b<=b.t || a.t>=b.b);
        labels.push_back(a);
        if(svg && w) fprintf(svg,"<text x='%d' y='%d' font-family='monospace' font-size='%d' textLength='%d' lengthAdjust='spacingAndGlyphs' fill='#%06x'>%s</text>\n",x,y+7*size,10*size,w,rgb(ink),s);
    }
};

int main(int argc,char **argv) {
    using namespace muse_ui;
    Display d;
    assert(navigate(Player,'h')==Help && navigate(Help,'h')==Player);
    assert(navigate(Help,'t')==Timing && navigate(Timing,'t')==Player);
    assert(navigate(Timing,'g')==Player);
    Info info={"Progressive Techno","Two-Part Invention","A harmonic minor",
               "FM Electric Piano","Cathedral tenor","Ch+Ec+Rv",208,255,150,24,24,4294967295UL,100.0,123.4};
    for(auto page:{Player, Help, Timing}) draw(d,page,info);
    if(argc==2) {
        d.svg=fopen(argv[1],"w"); assert(d.svg);
        fprintf(d.svg,"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 276' width='720' height='828'>");
        Info demo={"Synthwave","Retro motif","D Dorian","FM Electric Piano","Pulse bass","Ch+Ec+Rv",108,128,100,1,24,2,0,0};
        draw(d,Player,demo);
        fprintf(d.svg,"<g transform='translate(0 141)'>");
        draw(d,Help,demo);
        fprintf(d.svg,"</g></svg>");
        fclose(d.svg);
    }
    puts("Cardputer player, help, timing and page navigation checked");
}
