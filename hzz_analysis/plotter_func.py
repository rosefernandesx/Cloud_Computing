import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
from common import *
import awkward as ak
import os

def get_data(all_samples):
    data = {}
    for s in all_samples:
        data[s] = ak.concatenate(all_samples[s])
    return data

# Main plot
def update_plot(received_data):

    xmin = 80 * GeV
    xmax = 250 * GeV

    # Histogram bin setup
    step_size = 2.5 * GeV
    bin_edges = np.arange(start=xmin, # The interval includes this value
                        stop=xmax+step_size, # The interval doesn't include this value
                        step=step_size ) # Spacing between values
    bin_centres = np.arange(start=xmin+step_size/2, # The interval includes this value
                            stop=xmax+step_size/2, # The interval doesn't include this value
                            step=step_size ) # Spacing between values

    signal_name = r'Signal ($m_H$ = 125 GeV)'

    data_x = np.zeros(len(bin_centres))
    if 'Data' in received_data:
        data_x,_ = np.histogram(ak.to_numpy(received_data['Data']['mass']),
                                bins=bin_edges ) # histogram the data
    data_x_errors = np.sqrt( data_x ) # statistical error on the data

    signal_x = np.array([])
    signal_weights = np.array([])
    signal_color = defs[signal_name]['color'] # get the colour for the signal bar
    if signal_name in received_data:
        signal_x = ak.to_numpy(received_data[signal_name]['mass']) # histogram the signal
        signal_weights = ak.to_numpy(received_data[signal_name].totalWeight) # get the weights of the signal events

    mc_x = [] # define list to hold the Monte Carlo histogram entries
    mc_weights = [] # define list to hold the Monte Carlo weights
    mc_colors = [] # define list to hold the colors of the Monte Carlo bars
    mc_labels = [] # define list to hold the legend labels of the Monte Carlo bars

    for s in defs:
        if s not in ['Data', signal_name] and s in received_data: # if not data nor signal, and it has arrived
            mc_x.append( ak.to_numpy(received_data[s]['mass']) ) # append to the list of Monte Carlo histogram entries
            mc_weights.append( ak.to_numpy(received_data[s].totalWeight) ) # append to the list of Monte Carlo weights
            mc_colors.append( defs[s]['color'] ) # append to the list of Monte Carlo bar colors
            mc_labels.append( s ) # append to the list of Monte Carlo legend labels

    # Start Plot
    fig, main_axes = plt.subplots(figsize=(12, 8))

    # plot the data points
    main_axes.errorbar(x=bin_centres, y=data_x, yerr=data_x_errors,
                        fmt='ko', # 'k' means black and 'o' is for circles
                        label='Data')

    mc_x_tot = np.zeros(len(bin_centres))
    mc_x_err = np.zeros(len(bin_centres))

    if len(mc_x) > 0:
        # plot the Monte Carlo bars
        main_axes.hist(mc_x, bins=bin_edges,
                        weights=mc_weights, stacked=True,
                        color=mc_colors, label=mc_labels )

        mc_x_tot = np.histogram(np.hstack(mc_x), bins=bin_edges, weights=np.hstack(mc_weights))[0] # stacked background MC y-axis value

        # calculate MC statistical uncertainty: sqrt(sum w^2)
        mc_x_err = np.sqrt(np.histogram(np.hstack(mc_x), bins=bin_edges, weights=np.hstack(mc_weights)**2)[0])

    # plot the signal bar
    signal_y = np.zeros(len(bin_centres))
    if len(signal_x) > 0:
        main_axes.hist(signal_x, bins=bin_edges, bottom=mc_x_tot,
                        weights=signal_weights, color=signal_color,
                        label=signal_name)
        signal_y = np.histogram(signal_x, bins=bin_edges, weights=signal_weights)[0]

    # plot the statistical uncertainty
    if len(mc_x) > 0:
        main_axes.bar(bin_centres, # x
                        2*mc_x_err, # heights
                        alpha=0.5, # half transparency
                        bottom=mc_x_tot-mc_x_err, color='none',
                        hatch="////", width=step_size, label='Stat. Unc.' )

    # set the x-limit of the main axes
    main_axes.set_xlim( left=xmin, right=xmax )

    # separation of x axis minor ticks
    main_axes.xaxis.set_minor_locator( AutoMinorLocator() )

    # set the axis tick parameters for the main axes
    main_axes.tick_params(which='both', # ticks on both x and y axes
                            direction='in', # Put ticks inside and outside the axes
                            top=True, # draw ticks on the top axis
                            right=True ) # draw ticks on right axis

    # x-axis label
    main_axes.set_xlabel(r'4-lepton invariant mass $\mathrm{m_{4l}}$ [GeV]',
                        fontsize=13, x=1, horizontalalignment='right' )

    # write y-axis label for main axes
    main_axes.set_ylabel('Events / '+str(step_size)+' GeV',
                            y=1, horizontalalignment='right')

    # set y-axis limits for main axes
    ymax = max(np.amax(data_x), np.amax(mc_x_tot + signal_y), 1)
    main_axes.set_ylim( bottom=0, top=ymax*2.0 )

    # add minor ticks on y-axis for main axes
    main_axes.yaxis.set_minor_locator( AutoMinorLocator() )

    # Add text 'ATLAS Open Data' on plot
    plt.text(0.1, # x
                0.93, # y
                'ATLAS Open Data', # text
                transform=main_axes.transAxes, # coordinate system used is that of main_axes
                fontsize=16 )

    # Add text 'for education' on plot
    plt.text(0.1, # x
                0.88, # y
                'for education', # text
                transform=main_axes.transAxes, # coordinate system used is that of main_axes
                style='italic',
                fontsize=12 )

    # Add energy and luminosity
    lumi_used = str(round(lumi*fraction, 2)) # luminosity to write on the plot (CHANGED: rounded)
    plt.text(0.1, # x
                0.82, # y
                r'$\sqrt{s}$=13 TeV,$\int$L dt = '+lumi_used+' fb$^{-1}$', # text
                transform=main_axes.transAxes,fontsize=16 ) # coordinate system used is that of main_axes

    # Add a label for the analysis carried out
    plt.text(0.1, # x
                0.76, # y
                r'$H \rightarrow ZZ^* \rightarrow 4\ell$', # text
                transform=main_axes.transAxes,fontsize=16 ) # coordinate system used is that of main_axes

    # draw the legend
    main_axes.legend( frameon=False, fontsize=16 ) # no box around the legend

    plt.savefig("output/tmp_plot.png")
    os.replace("output/tmp_plot.png", "output/output_plot.png")
    plt.close(fig)

    return
